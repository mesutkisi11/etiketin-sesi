"""Simulation-based power analysis for the label-effect experiment.

Design (docs/tasarim-incelemesi.md): n_pairs pairs x 5 morph levels. Every participant
hears every sound once. The label condition (positive / negative / none) is assigned
per pair and balanced in blocks of three participants, so each pair gets each
condition once per block (`assign_conditions`; the experiment app uses the same rule).

Generative model (7-point rating, rounded and clipped):
    y[p, s] = mu + u[p] + v[s] - rough_effect * R[s]
              + L[p, s] * (beta + u_L[p] + gamma * A[s] - eta * R[s] + c[pair] + w[s]) + e[p, s]
    L = +0.5 positive label, -0.5 negative label, 0 no label
    A = morph ambiguity 1 - |2 alpha - 1| (peaks at alpha = 0.5), standardized
    R, S = roughness and sharpness, standardized (H3 uses R)
    H_cu observed = A + noise with reliability h_reliability (manipulation check)

Analysis is by item, as in analysis/report.py:
    delta[s] = mean(pos) - mean(neg)
    H1: one-sample t-test of delta against 0
    H2: OLS delta ~ A + C(pair)      (ambiguity is manipulated within pair)
    H3: OLS delta ~ A + R + S + C(pair), test of R
Effect sizes are assumptions; replace them with pilot estimates.

Example:
    python analysis/power_sim.py --sounds 40 --participants 80 120 160
"""

import argparse
import itertools

import numpy as np
from scipy import stats

ALPHAS = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
LABEL_VALUE = np.array([0.5, -0.5, 0.0])
CONDITIONS = np.array(["olumlu", "olumsuz", "yok"])

DEFAULTS = {
    "beta": 0.6,
    "gamma": 0.25,
    "eta": 0.15,
    "rough_effect": 0.4,
    "sd_part": 0.6,
    "sd_part_label": 0.3,
    "sd_sound": 0.9,
    "sd_pair_delta": 0.3,
    "sd_slope": 0.3,
    "sd_resid": 1.2,
    "h_reliability": 0.8,
}


def zscore(x):
    return (x - x.mean()) / x.std()


def make_sounds(rng, n_pairs):
    pair = np.repeat(np.arange(n_pairs), len(ALPHAS))
    alpha = np.tile(ALPHAS, n_pairs)
    pair_rough = rng.standard_normal(n_pairs)[pair]
    pair_sharp = rng.standard_normal(n_pairs)[pair]
    return {
        "pair": pair,
        "alpha": alpha,
        "A": zscore(1 - np.abs(2 * alpha - 1)),
        "R": zscore(0.7 * pair_rough + 0.7 * rng.standard_normal(len(pair))),
        "S": zscore(0.7 * pair_sharp + 0.7 * rng.standard_normal(len(pair))),
    }


def assign_conditions(rng, n_part, n_pairs):
    """Condition index (0 pos, 1 neg, 2 none) per participant x pair, balanced in blocks of 3."""
    cond = np.empty((n_part, n_pairs), dtype=int)
    for start in range(0, n_part, 3):
        perm = rng.permutation(n_pairs)
        for offset in range(min(3, n_part - start)):
            cond[start + offset] = (perm + offset) % 3
    return cond


def simulate_ratings(rng, n_part, n_pairs, p):
    snd = make_sounds(rng, n_pairs)
    n_sounds = len(snd["pair"])
    delta_true = (
        p["beta"]
        + p["gamma"] * snd["A"]
        - p["eta"] * snd["R"]
        + rng.standard_normal(n_pairs)[snd["pair"]] * p["sd_pair_delta"]
        + rng.standard_normal(n_sounds) * p["sd_slope"]
    )
    cond = assign_conditions(rng, n_part, n_pairs)[:, snd["pair"]]
    labels = LABEL_VALUE[cond]
    slope = delta_true + rng.standard_normal((n_part, 1)) * p["sd_part_label"]
    y = (
        4.0
        + rng.standard_normal((n_part, 1)) * p["sd_part"]
        + rng.standard_normal((1, n_sounds)) * p["sd_sound"]
        - p["rough_effect"] * snd["R"]
        + labels * slope
        + rng.standard_normal((n_part, n_sounds)) * p["sd_resid"]
    )
    noise_sd = np.sqrt((1 - p["h_reliability"]) / p["h_reliability"])
    snd["H_obs"] = snd["A"] + rng.standard_normal(n_sounds) * noise_sd
    return {"y": np.clip(np.rint(y), 1, 7), "cond": cond, "sounds": snd, "delta_true": delta_true}


def ols_pvalue(X, y, j):
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    df = len(y) - X.shape[1]
    cov = resid @ resid / df * np.linalg.inv(X.T @ X)
    return 2 * stats.t.sf(abs(coef[j] / np.sqrt(cov[j, j])), df)


def by_item_delta(y, cond):
    pos, neg = cond == 0, cond == 1
    return (y * pos).sum(0) / pos.sum(0) - (y * neg).sum(0) / neg.sum(0)


def simulate_once(rng, n_part, n_pairs, p):
    sim = simulate_ratings(rng, n_part, n_pairs, p)
    snd = sim["sounds"]
    delta = by_item_delta(sim["y"], sim["cond"])
    pair_dummies = (snd["pair"][:, None] == np.arange(n_pairs)).astype(float)
    p_h1 = stats.ttest_1samp(delta, 0.0).pvalue
    p_h2 = ols_pvalue(np.column_stack([snd["A"], pair_dummies]), delta, 0)
    p_h3 = ols_pvalue(np.column_stack([snd["R"], snd["A"], snd["S"], pair_dummies]), delta, 0)
    return p_h1, p_h2, p_h3


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--participants", type=int, nargs="+", default=[60, 120, 180, 240])
    ap.add_argument("--sounds", type=int, nargs="+", default=[24, 32, 40, 48], help="multiples of 5 (pairs x 5)")
    ap.add_argument("--gamma", type=float, nargs="+", default=[0.15, 0.25], help="change in delta per SD of ambiguity")
    for name in ["beta", "eta", "rough_effect", "sd_part", "sd_part_label", "sd_sound", "sd_pair_delta"]:
        ap.add_argument(f"--{name.replace('_', '-')}", type=float, default=DEFAULTS[name])
    ap.add_argument("--sd-slope", type=float, default=DEFAULTS["sd_slope"], help="sound-specific label effect")
    ap.add_argument("--sd-resid", type=float, default=DEFAULTS["sd_resid"])
    ap.add_argument("--h-reliability", type=float, default=DEFAULTS["h_reliability"])
    ap.add_argument("--sims", type=int, default=1000)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    params = {k: getattr(args, k) for k in DEFAULTS}
    print(f"beta={args.beta}  eta={args.eta}  sd_slope={args.sd_slope}  sims={args.sims}")
    print(f"{'gamma':>6} {'N':>5} {'sounds':>7} {'power H1':>9} {'power H2':>9} {'power H3':>9}")
    for gamma, n_sounds, n_part in itertools.product(args.gamma, args.sounds, args.participants):
        params["gamma"] = gamma
        n_pairs = n_sounds // len(ALPHAS)
        pvals = np.array([simulate_once(rng, n_part, n_pairs, params) for _ in range(args.sims)])
        pw = (pvals < args.alpha).mean(0)
        print(f"{gamma:>6.2f} {n_part:>5} {n_pairs * 5:>7} {pw[0]:>9.2f} {pw[1]:>9.2f} {pw[2]:>9.2f}")


if __name__ == "__main__":
    main()
