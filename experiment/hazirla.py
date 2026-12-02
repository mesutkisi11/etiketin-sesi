"""Prepare the experiment site: copy the 40 sounds under opaque codes and write the manifest.

File names on the site must not reveal the pair or morph level, so every sound gets a random
code (s01..s40) and every pair a code (c1..c8). The mapping is written to experiment/anahtar.csv
(kept in the repo, never deployed); experiment/donustur.py uses it to restore ses/cift/alpha.

Source files: <src>/<pair>_a<000|025|050|075|100>.wav (the selected seed per sound).
With --dev, every pair is filled with the crackle test morphs so the flow can be tested
before the final sounds exist. Output is 16-bit PCM (the -33 LUFS level is kept).

Example:
    python experiment/hazirla.py stimuli/final
    python experiment/hazirla.py --dev
"""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
import yaml

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "experiment" / "site"
ALPHAS = [0, 25, 50, 75, 100]
TARGET_LUFS = -33.0
DEV_FILES = {
    0: "crackle_lin_a000_s000.wav",
    25: "crackle_slerp_a025_s000.wav",
    50: "crackle_slerp_a050_s000.wav",
    75: "crackle_slerp_a075_s000.wav",
    100: "crackle_lin_a100_s000.wav",
}


def source(src, pair, alpha, dev):
    if dev:
        return ROOT / "stimuli" / "test_morf" / DEV_FILES[alpha]
    return src / f"{pair}_a{alpha:03d}.wav"


def pink_noise(rng, n, sr):
    spectrum = np.fft.rfft(rng.standard_normal(n))
    freqs = np.fft.rfftfreq(n, 1 / sr)
    spectrum[1:] /= np.sqrt(freqs[1:])
    spectrum[0] = 0
    y = np.fft.irfft(spectrum, n)
    meter = pyln.Meter(sr)
    return pyln.normalize.loudness(y, meter.integrated_loudness(y), TARGET_LUFS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path, nargs="?", default=ROOT / "stimuli" / "final")
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    pairs = yaml.safe_load((ROOT / "stimuli" / "prompts.yaml").read_text(encoding="utf-8"))["pairs"]
    pair_codes = [f"c{i}" for i in rng.permutation(len(pairs)) + 1]
    sound_codes = iter(f"s{i:02d}" for i in rng.permutation(len(pairs) * len(ALPHAS)) + 1)

    out = SITE / "sesler"
    out.mkdir(parents=True, exist_ok=True)
    manifest = {"ciftler": [], "sesler": [], "kalibrasyon": "sesler/kalibrasyon.wav"}
    key = []
    for pair, pcode in zip(pairs, pair_codes, strict=True):
        manifest["ciftler"].append({"kod": pcode, "olumlu": pair["a"]["label_tr"], "olumsuz": pair["b"]["label_tr"]})
        for alpha in ALPHAS:
            code = next(sound_codes)
            y, sr = sf.read(source(args.src, pair["id"], alpha, args.dev))
            sf.write(out / f"{code}.wav", y, sr, subtype="PCM_16")
            manifest["sesler"].append({"kod": code, "cift": pcode, "dosya": f"sesler/{code}.wav"})
            key.append(
                {
                    "kod": code,
                    "ses": f"{pair['id']}_a{alpha:03d}",
                    "cift_kod": pcode,
                    "cift": pair["id"],
                    "alpha": alpha / 100,
                }
            )

    sf.write(out / "kalibrasyon.wav", pink_noise(rng, 4 * 44100, 44100), 44100, subtype="PCM_16")
    manifest["sesler"].sort(key=lambda s: s["kod"])
    manifest["gelistirme"] = args.dev
    (SITE / "uyaranlar.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(ROOT / "experiment" / "anahtar.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(key[0]))
        writer.writeheader()
        writer.writerows(sorted(key, key=lambda r: r["kod"]))
    print(f"{len(key)} ses -> {out}" + ("  (GELİŞTİRME: tüm çiftler crackle test sesleri)" if args.dev else ""))


if __name__ == "__main__":
    main()
