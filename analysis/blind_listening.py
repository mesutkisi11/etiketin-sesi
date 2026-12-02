"""Compare blind listening answers with the true morph level and method.

Inputs: the CSV downloaded from kor_dinle.html and the key written by make_blind_test.py.
Outputs a per-clip table, Spearman correlations per method and a two-panel figure:
rain-frying rating vs. true alpha, and naturalness vs. true alpha.

Example:
    python analysis/blind_listening.py stimuli/test_morf/kor/kor_dinleme_cevaplar.csv \
        stimuli/test_morf/kor/anahtar.csv stimuli/test_morf/kor/sonuc.png
"""

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

COLORS = {"lin": "#c4553b", "slerp": "#2b6cb0"}
NAMES = {"lin": "doğrusal", "slerp": "slerp"}


def load(answers_path, key_path):
    answers = pd.read_csv(answers_path)
    key = pd.read_csv(key_path)
    key["method"] = key.dosya.str.extract(r"_(lin|slerp)_")[0]
    key["alpha"] = key.dosya.str.extract(r"_a(\d{3})_")[0].astype(int) / 100
    d = answers.merge(key, on="kod", how="left")
    endpoints = d[d.alpha.isin([0, 1])]
    shared = endpoints[endpoints.method == "lin"].assign(method="slerp")
    return pd.concat([d, shared], ignore_index=True)


def plot(d, out):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    rated = d[d.atlandi == 0]
    for m, g in rated.groupby("method"):
        g = g.sort_values("alpha")
        axes[0].plot(g.alpha, g.yagmur_kizartma, "o-", color=COLORS[m], label=NAMES[m])
        axes[1].plot(g.alpha, g.dogallik, "o-", color=COLORS[m], label=NAMES[m])
    axes[0].plot([0, 1], [0, 100], ":", color="#999", label="ideal (doğrusal)")
    axes[0].set(xlabel="gerçek morf düzeyi (α)", ylabel="0 = yağmur, 100 = kızartma", ylim=(-5, 105))
    axes[1].set(xlabel="gerçek morf düzeyi (α)", ylabel="doğallık (1–7)", ylim=(0.5, 7.5))
    axes[0].set_title("Algılanan konum")
    axes[1].set_title("Doğallık")
    for ax in axes:
        ax.grid(alpha=0.3)
        ax.legend(frameon=False)
    for _, r in d[d.atlandi == 1].iterrows():
        axes[0].axvline(r.alpha, color=COLORS[r.method], alpha=0.25, lw=6)
    fig.savefig(out, dpi=150)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("answers", type=Path)
    ap.add_argument("key", type=Path)
    ap.add_argument("figure", type=Path)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    d = load(args.answers, args.key)
    cols = ["method", "alpha", "yagmur_kizartma", "dogallik", "atlandi", "dinleme_sayisi"]
    print(d.sort_values(["method", "alpha"])[cols].to_string(index=False))
    rated = d[d.atlandi == 0]
    print("\nSpearman rho (alpha ile algilanan konum), ortalama dogallik (ara duzeyler):")
    for m, g in rated.groupby("method"):
        mid = g[~g.alpha.isin([0, 1])]
        print(
            f"  {NAMES[m]:9s} rho={g.alpha.corr(g.yagmur_kizartma, method='spearman'):+.2f}  "
            f"dogallik={mid.dogallik.mean():.1f}  atlanan={int(d[(d.method == m) & (d.atlandi == 1)].shape[0])}"
        )
    plot(d, args.figure)
    print(f"\nfigure -> {args.figure}")


if __name__ == "__main__":
    main()
