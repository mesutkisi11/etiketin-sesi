"""Prepare experiment-ready clips: trim, fade, convert to mono, loudness-normalize.

All clips share one target (-33 LUFS by default). A clip whose true peak (4x oversampled)
exceeds the limit is not written: lower the target for every clip instead of limiting one.

Two subcommands:
    prepare  - process every wav in a folder
    mix      - waveform mix of two sources at given ratios (each source loudness-matched first)

Examples:
    python stimuli/mix_normalize.py prepare stimuli/raw stimuli/final
    python stimuli/mix_normalize.py mix rain.wav frying.wav stimuli/mixes --ratios 0.25 0.5 0.75
"""

import argparse
from pathlib import Path

import librosa
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly

SR = 44100


def load(path, sr=SR, mono=True):
    y, _ = librosa.load(path, sr=sr, mono=mono)
    return y


def trim(y, sr, start_s, dur_s):
    a = int(start_s * sr)
    b = a + int(dur_s * sr)
    if b > len(y):
        raise ValueError(f"clip too short: need {b / sr:.2f}s, have {len(y) / sr:.2f}s")
    return y[a:b]


def fade(y, sr, fade_s):
    n = int(fade_s * sr)
    ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))
    y = y.copy()
    y[:n] *= ramp
    y[-n:] *= ramp[::-1]
    return y


def normalize(y, sr, target_lufs):
    meter = pyln.Meter(sr)
    return pyln.normalize.loudness(y, meter.integrated_loudness(y), target_lufs)


def true_peak_dbtp(y):
    return 20 * np.log10(np.max(np.abs(resample_poly(y, 4, 1))) + 1e-12)


def finalize(y, sr, start_s, dur_s, fade_s, target_lufs):
    return normalize(fade(trim(y, sr, start_s, dur_s), sr, fade_s), sr, target_lufs)


def write(path, y, sr, max_true_peak):
    tp = true_peak_dbtp(y)
    if tp > max_true_peak:
        print(f"{path.name}: NOT WRITTEN, true peak {tp:+.1f} dBTP > {max_true_peak} (lower --lufs for all clips)")
        return False
    sf.write(path, y.astype(np.float32), sr, subtype="PCM_24")
    print(f"{path.name}: true peak {tp:+.1f} dBTP OK")
    return True


def mix(ya, yb, sr, ratio, target_lufs):
    n = min(len(ya), len(yb))
    ya, yb = normalize(ya[:n], sr, target_lufs), normalize(yb[:n], sr, target_lufs)
    return (1 - ratio) * ya + ratio * yb


def cmd_prepare(args):
    args.dst.mkdir(parents=True, exist_ok=True)
    ok = [
        write(
            args.dst / f.name,
            finalize(load(f), SR, args.start, args.dur, args.fade, args.lufs),
            SR,
            args.max_true_peak,
        )
        for f in sorted(args.src.glob("*.wav"))
    ]
    print(f"{sum(ok)}/{len(ok)} clips within true-peak limit")


def cmd_mix(args):
    args.dst.mkdir(parents=True, exist_ok=True)
    ya, yb = load(args.a), load(args.b)
    for r in args.ratios:
        y = finalize(mix(ya, yb, SR, r, args.lufs), SR, args.start, args.dur, args.fade, args.lufs)
        write(args.dst / f"{args.a.stem}__{args.b.stem}__r{round(r * 100):03d}.wav", y, SR, args.max_true_peak)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", type=float, default=1.0, help="trim start (s); skips generation onset artifacts")
    ap.add_argument("--dur", type=float, default=4.0)
    ap.add_argument("--fade", type=float, default=0.05)
    ap.add_argument(
        "--lufs",
        type=float,
        default=-33.0,
        help="common target loudness; -33 leaves true-peak headroom for impulsive sounds (rain, crackle)",
    )
    ap.add_argument("--max-true-peak", type=float, default=-1.0, help="dBTP, 4x oversampled (ITU-R BS.1770)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("prepare")
    p.add_argument("src", type=Path)
    p.add_argument("dst", type=Path)
    p.set_defaults(func=cmd_prepare)

    m = sub.add_parser("mix")
    m.add_argument("a", type=Path)
    m.add_argument("b", type=Path)
    m.add_argument("dst", type=Path)
    m.add_argument("--ratios", type=float, nargs="+", default=[0.25, 0.5, 0.75])
    m.set_defaults(func=cmd_mix)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
