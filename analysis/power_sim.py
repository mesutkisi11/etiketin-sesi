"""Simulation-based power analysis for the label-effect experiment.

Generative model (7-point rating scale, rounded and clipped):
    y[p, s] = mu + u[p] + v[s] + L[p, s] * (beta + gamma * H[s] + w[s]) + e[p, s]
    L = +0.5 (positive label), -0.5 (negative label), 0 (no label)
    H[s] ~ N(0, 1) is the true causal uncertainty (standardized),
    observed with noise so that its reliability is `h_reliability`.

Each participant hears every sound once; label conditions are balanced within
participant and randomly assigned to sounds. Analysis is by-item:
    delta[s] = mean(pos) - mean(neg)
    H1: one-sample t-test of delta against 0
    H2: OLS slope of delta on observed H
Effect sizes are assumptions; replace them with pilot estimates.
"""

import argparse
import itertools

import numpy as np
from scipy import stats

CONDITIONS = np.array([0.5, -0.5, 0.0])


def simulate_once(rng, n_part, n_sounds, beta, gamma, sd_part, sd_sound, sd_slope, sd_resid, h_rel):
    h_true = rng.standard_normal(n_sounds)
    h_obs = h_true + rng.standard_normal(n_sounds) * np.sqrt((1 - h_rel) / h_rel)
    delta_true = beta + gamma * h_true + rng.standard_normal(n_sounds) * sd_slope

    base = np.resize(CONDITIONS, n_sounds)
    labels = rng.permuted(np.tile(base, (n_part, 1)), axis=1)

    y = (
        4.0
        + rng.standard_normal((n_part, 1)) * sd_part
        + rng.standard_normal((1, n_sounds)) * sd_sound
        + labels * delta_true
        + rng.standard_normal((n_part, n_sounds)) * sd_resid
    )
    y = np.clip(np.rint(y), 1, 7)

    pos, neg = labels > 0, labels < 0
    delta_hat = (y * pos).sum(0) / pos.sum(0) - (y * neg).sum(0) / neg.sum(0)

    p_h1 = stats.ttest_1samp(delta_hat, 0.0).pvalue
    p_h2 = stats.linregress(h_obs, delta_hat).pvalue
    return p_h1, p_h2


def power(rng, n_sims, alpha, **kw):
    p = np.array([simulate_once(rng, **kw) for _ in range(n_sims)])
    return (p < alpha).mean(0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--participants", type=int, nargs="+", default=[60, 120, 180, 240])
    ap.add_argument("--sounds", type=int, nargs="+", default=[24, 32, 40, 48])
    ap.add_argument("--beta", type=float, default=0.6, help="mean label effect (pos - neg), scale points")
    ap.add_argument("--gamma", type=float, nargs="+", default=[0.15, 0.25], help="change in delta per SD of H_cu")
    ap.add_argument("--sd-part", type=float, default=0.6)
    ap.add_argument("--sd-sound", type=float, default=0.9)
    ap.add_argument("--sd-slope", type=float, default=0.3, help="sound-specific label effect not explained by H_cu")
    ap.add_argument("--sd-resid", type=float, default=1.2)
    ap.add_argument("--h-reliability", type=float, default=0.8)
    ap.add_argument("--sims", type=int, default=1000)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    print(f"beta={args.beta}  sd_slope={args.sd_slope}  H reliability={args.h_reliability}  sims={args.sims}")
    print(f"{'gamma':>6} {'N':>5} {'sounds':>7} {'power H1':>9} {'power H2':>9}")
    for gamma, n_sounds, n_part in itertools.product(args.gamma, args.sounds, args.participants):
        pw = power(
            rng,
            args.sims,
            args.alpha,
            n_part=n_part,
            n_sounds=n_sounds,
            beta=args.beta,
            gamma=gamma,
            sd_part=args.sd_part,
            sd_sound=args.sd_sound,
            sd_slope=args.sd_slope,
            sd_resid=args.sd_resid,
            h_rel=args.h_reliability,
        )
        print(f"{gamma:>6.2f} {n_part:>5} {n_sounds:>7} {pw[0]:>9.2f} {pw[1]:>9.2f}")


if __name__ == "__main__":
    main()
