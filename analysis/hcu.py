"""Causal uncertainty (H_cu, Ballas 1993) per sound from coded identification responses.

Input CSV columns: sound_id, participant_id, category
(`category` is the coded source category of a free-text answer, e.g. "rain", "frying").

H_cu = -sum_i p_i log2 p_i over response categories. With 15-20 listeners the plug-in
estimate is biased downward, so the Miller-Madow correction (K - 1) / (2N ln 2) is also reported.

Example:
    python analysis/hcu.py data/screening_coded.csv data/hcu.csv
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def entropy_bits(counts):
    p = counts / counts.sum()
    return abs(float((p * np.log2(p)).sum()))


def summarize(categories):
    counts = categories.value_counts()
    n, k = int(counts.sum()), len(counts)
    h = entropy_bits(counts.to_numpy())
    return pd.Series(
        {
            "n": n,
            "n_categories": k,
            "hcu_bits": h,
            "hcu_mm_bits": h + (k - 1) / (2 * n * np.log(2)),
            "modal_category": counts.index[0],
            "modal_agreement": counts.iloc[0] / n,
        }
    )


def compute(df):
    return df.groupby("sound_id")["category"].apply(summarize).unstack().reset_index()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    df = pd.read_csv(args.src)
    df["category"] = df["category"].astype(str).str.strip().str.lower()
    result = compute(df).sort_values("hcu_mm_bits")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.out, index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
