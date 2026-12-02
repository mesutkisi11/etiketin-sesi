"""Write a synthetic data set in the exact format the experiment will produce.

Uses the generator in analysis/power_sim.py, so the analysis pipeline can be run end to end
before real data exists. The true parameters are saved to sahte_gercek.json; analysis/report.py
detects that file, labels the report as SYNTHETIC and checks that the estimates recover them.

Files (the experiment app and screening round must produce the same columns):
    ratings.csv           katilimci, sira, ses, cift, alpha, kosul, etiket, hosluk, atlandi, sure_ms,
                          veri_kullanilmasin
    features.csv          file + acoustic features (features/extract.py)
    hcu.csv               sound_id, hcu_bits, hcu_mm_bits, ... (analysis/hcu.py)
    etiket_degerlik.csv   katilimci, etiket, puan (1-7, label read without sound)
    geri_cekme.csv        katilimci (codes withdrawn after the session)

Example:
    python -m analysis.fake_data data/sahte --participants 120
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from analysis.power_sim import CONDITIONS, DEFAULTS, simulate_ratings

PROMPTS = Path(__file__).resolve().parents[1] / "stimuli" / "prompts.yaml"


def sound_ids(pairs, snd):
    return [f"{pairs[k]['id']}_a{round(a * 100):03d}" for k, a in zip(snd["pair"], snd["alpha"], strict=True)]


def fake_features(rng, ids, snd):
    n = len(ids)
    noise = rng.standard_normal((12, n))
    R, S = snd["R"], snd["S"]
    loud = 16 + 1.5 * noise[0]
    return pd.DataFrame(
        {
            "file": [f"{i}.wav" for i in ids],
            "loudness_sone": loud,
            "loudness_n5_sone": loud + 1 + 0.5 * np.abs(noise[1]),
            "sharpness_acum": 1.9 + 0.35 * S,
            "roughness_asper": np.clip(0.15 + 0.06 * R, 0.02, None),
            "tonality_tnr_db": np.clip(1.5 + 2 * noise[2], 0, None),
            "fluct_index": np.clip(0.3 + 0.1 * noise[3], 0, None),
            "band_2k_5k5_ratio": np.clip(0.15 + 0.05 * S + 0.03 * noise[4], 0.01, None),
            "spectral_centroid_hz": 2000 + 400 * S + 150 * noise[5],
            "spectral_flatness": np.exp(-9.5 + 0.5 * noise[6]),
            "zero_crossing_rate": 0.12 + 0.02 * S + 0.01 * noise[7],
            "mod_1_16hz_ratio": np.clip(0.3 + 0.05 * R + 0.05 * noise[8], 0.01, None),
            "mod_depth_1_16hz": np.clip(1.8 + 0.4 * R + 0.3 * noise[9], 0.1, None),
        }
    )


def fake_ratings(rng, sim, ids, pairs, skip_rate):
    n_part, n_sounds = sim["y"].shape
    codes = [f"P{c:05d}" for c in rng.choice(100000, n_part, replace=False)]
    rows = []
    for p in range(n_part):
        order = rng.permutation(n_sounds)
        for rank, s in enumerate(order, start=1):
            k = sim["sounds"]["pair"][s]
            kosul = CONDITIONS[sim["cond"][p, s]]
            etiket = {"olumlu": pairs[k]["a"]["label_tr"], "olumsuz": pairs[k]["b"]["label_tr"]}.get(kosul, "")
            skipped = rng.random() < skip_rate
            rows.append(
                {
                    "katilimci": codes[p],
                    "sira": rank,
                    "ses": ids[s],
                    "cift": pairs[k]["id"],
                    "alpha": sim["sounds"]["alpha"][s],
                    "kosul": kosul,
                    "etiket": etiket,
                    "hosluk": np.nan if skipped else sim["y"][p, s],
                    "atlandi": int(skipped),
                    "sure_ms": int(rng.gamma(4, 1500)),
                    "veri_kullanilmasin": 0,
                }
            )
    df = pd.DataFrame(rows)
    df.loc[df.katilimci == codes[0], "veri_kullanilmasin"] = 1
    return df, codes


def fake_hcu(ids, snd):
    bits = np.clip(1.2 + 0.5 * snd["H_obs"], 0, None)
    return pd.DataFrame({"sound_id": ids, "n": 20, "hcu_bits": bits, "hcu_mm_bits": bits + 0.15})


def fake_valence(rng, pairs, n_resp=30):
    rows = []
    for pair in pairs:
        for side, mean in (("a", rng.normal(5.3, 0.5)), ("b", rng.normal(3.0, 0.6))):
            scores = np.clip(np.rint(mean + rng.normal(0, 1.2, n_resp)), 1, 7)
            rows += [
                {"katilimci": f"D{i:03d}", "etiket": pair[side]["label_tr"], "puan": v} for i, v in enumerate(scores)
            ]
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("--participants", type=int, default=120)
    ap.add_argument("--skip-rate", type=float, default=0.02)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    pairs = yaml.safe_load(PROMPTS.read_text(encoding="utf-8"))["pairs"]
    sim = simulate_ratings(rng, args.participants, len(pairs), DEFAULTS)
    ids = sound_ids(pairs, sim["sounds"])

    args.out.mkdir(parents=True, exist_ok=True)
    ratings, codes = fake_ratings(rng, sim, ids, pairs, args.skip_rate)
    ratings.to_csv(args.out / "ratings.csv", index=False)
    fake_features(rng, ids, sim["sounds"]).to_csv(args.out / "features.csv", index=False)
    fake_hcu(ids, sim["sounds"]).to_csv(args.out / "hcu.csv", index=False)
    fake_valence(rng, pairs).to_csv(args.out / "etiket_degerlik.csv", index=False)
    pd.DataFrame({"katilimci": [codes[1]]}).to_csv(args.out / "geri_cekme.csv", index=False)

    truth = {
        "params": DEFAULTS,
        "n_participants": args.participants,
        "delta_true": dict(zip(ids, np.round(sim["delta_true"], 4).tolist(), strict=True)),
        "withdrawn": [codes[0], codes[1]],
    }
    (args.out / "sahte_gercek.json").write_text(json.dumps(truth, indent=2), encoding="utf-8")
    print(f"{args.participants} katılımcı, {len(ids)} ses -> {args.out}")


if __name__ == "__main__":
    main()
