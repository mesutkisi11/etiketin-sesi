"""Extract psychoacoustic, spectral and modulation features for every wav in a folder.

Psychoacoustic metrics come from MoSQITo (loudness, sharpness, roughness, tonality).
MoSQITo has no fluctuation strength, so `fluct_index` is a proxy: the modulation spectrum
of the time-varying loudness, weighted with Zwicker's band-pass characteristic peaking at 4 Hz.
It is not calibrated in vacil; use it for relative comparisons only.

MoSQITo expects pressure in Pa. Digital samples are scaled with one fixed calibration:
a clip at `--ref-lufs` (the target used by mix_normalize.py) is assumed to play at
`--ref-db-spl`. Defaults: -30 LUFS -> 65 dB SPL, a comfortable headphone level.
Keep both constant across a study; the values are indices, not measured exposure.

Example:
    python features/extract.py stimuli/final data/features.csv
"""

import argparse
from pathlib import Path

import librosa
import numpy as np
import pandas as pd
from mosqito.sq_metrics import loudness_zwtv, roughness_dw, sharpness_din_from_loudness, tnr_ecma_st

SR = 48000


def modulation_spectrum(envelope, rate):
    env = envelope - envelope.mean()
    power = np.abs(np.fft.rfft(env * np.hanning(len(env)))) ** 2
    freqs = np.fft.rfftfreq(len(env), 1 / rate)
    return freqs, power / (envelope.mean() ** 2 * len(env) + 1e-12)


def band_ratio(freqs, power, lo, hi):
    band = (freqs >= lo) & (freqs <= hi)
    return power[band].sum() / (power[freqs > 0].sum() + 1e-12)


def psychoacoustic(y, sr):
    n, n_spec, _, t = loudness_zwtv(y, sr, field_type="free")
    s = sharpness_din_from_loudness(n, n_spec)
    r, _, _, _ = roughness_dw(y, sr, overlap=0.5)
    t_tnr, _, _, _ = tnr_ecma_st(y, sr, prominence=False)

    rate = 1 / np.median(np.diff(t))
    steady = t >= 0.2
    f, p = modulation_spectrum(n[steady], rate)
    weight = 1 / ((f / 4) + (4 / np.maximum(f, 1e-3)))
    in_range = (f >= 0.25) & (f <= 32)
    return {
        "loudness_sone": float(np.mean(n[steady])),
        "loudness_n5_sone": float(np.percentile(n[steady], 95)),
        "sharpness_acum": float(np.mean(s[steady])),
        "roughness_asper": float(np.mean(r)),
        "tonality_tnr_db": float(np.atleast_1d(t_tnr)[0]) if np.size(t_tnr) else 0.0,
        "fluct_index": float(np.sqrt((p[in_range] * weight[in_range]).sum())),
    }


def spectral(y, sr):
    stft = np.abs(librosa.stft(y, n_fft=2048, hop_length=512)) ** 2
    freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
    spec = stft.mean(axis=1)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13).mean(axis=1)

    hop = sr // 200
    env = librosa.feature.rms(y=y, frame_length=2 * hop, hop_length=hop)[0]
    mf, mp = modulation_spectrum(env, sr / hop)

    return {
        "band_2k_5k5_ratio": float(band_ratio(freqs, spec, 2000, 5500)),
        "spectral_centroid_hz": float(librosa.feature.spectral_centroid(S=stft, sr=sr).mean()),
        "spectral_flatness": float(librosa.feature.spectral_flatness(S=stft).mean()),
        "zero_crossing_rate": float(librosa.feature.zero_crossing_rate(y).mean()),
        "mod_1_16hz_ratio": float(band_ratio(mf, mp, 1, 16)),
        "mod_depth_1_16hz": float(np.sqrt(mp[(mf >= 1) & (mf <= 16)].sum())),
        **{f"mfcc_{i}": float(v) for i, v in enumerate(mfcc)},
    }


def extract(path, ref_lufs, ref_db_spl):
    y, _ = librosa.load(path, sr=SR, mono=True)
    pa = y * 20e-6 * 10 ** ((ref_db_spl - ref_lufs) / 20)
    return {"file": Path(path).name, "duration_s": len(y) / SR, **psychoacoustic(pa, SR), **spectral(y, SR)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--ref-lufs", type=float, default=-30.0)
    ap.add_argument("--ref-db-spl", type=float, default=65.0)
    args = ap.parse_args()

    files = sorted(args.src.glob("*.wav"))
    rows = []
    for f in files:
        rows.append(extract(f, args.ref_lufs, args.ref_db_spl))
        print(f"{f.name}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(args.out, index=False)
    print(f"{len(rows)} files -> {args.out}")


if __name__ == "__main__":
    main()
