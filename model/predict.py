"""Prediction models (H4) with leave-one-pair-out cross-validation and linear SHAP.

Model A: acoustic features -> mean pleasantness per (sound, label condition)
Model B: acoustic + label features -> mean pleasantness per (sound, label condition)
Model C: acoustic features -> label effect delta per sound

Morphs of one pair share source sounds, so every split holds out a whole pair
(LeaveOneGroupOut, group = pair). Model C has one row per sound (40), so it is ridge only.
For ridge, SHAP values are exact: phi_ij = coef_j * z_ij on standardized features. Their
uncertainty comes from a bootstrap over pairs.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge, RidgeCV
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = [
    "loudness_sone",
    "loudness_n5_sone",
    "sharpness_acum",
    "roughness_asper",
    "tonality_tnr_db",
    "fluct_index",
    "band_2k_5k5_ratio",
    "spectral_centroid_hz",
    "spectral_flatness",
    "zero_crossing_rate",
    "mod_1_16hz_ratio",
    "mod_depth_1_16hz",
]
LABEL_FEATURES = ["L", "etiket_degerlik", "uyum"]


def ridge():
    return make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 3, 30)))


def forest():
    return RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=0)


def evaluate(make_model, X, y, groups):
    pred = cross_val_predict(make_model(), X, y, groups=groups, cv=LeaveOneGroupOut())
    return r2_score(y, pred), mean_absolute_error(y, pred), pred


def linear_shap(X, y, groups, n_boot=500, seed=0):
    full = ridge().fit(X, y)
    alpha = full[-1].alpha_
    phi = np.abs(full[0].transform(X) * full[-1].coef_).mean(0)

    rng = np.random.default_rng(seed)
    pair_ids = np.unique(groups)
    boot = []
    for _ in range(n_boot):
        idx = np.concatenate([np.flatnonzero(groups == g) for g in rng.choice(pair_ids, len(pair_ids))])
        m = make_pipeline(StandardScaler(), Ridge(alpha=alpha)).fit(X.iloc[idx], y[idx])
        boot.append(np.abs(m[0].transform(X) * m[-1].coef_).mean(0))
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    return pd.DataFrame({"ozellik": X.columns, "ort_abs_shap": phi, "alt": lo, "ust": hi}).sort_values(
        "ort_abs_shap", ascending=False
    )


def run(trials, sounds, delta):
    feats = [f for f in FEATURES if f in sounds.columns] + [c for c in sounds.columns if c.startswith("clap_")]
    cells = (
        trials.groupby(["ses", "kosul"])
        .agg(hosluk=("hosluk", "mean"), cift=("cift", "first"), **{c: (c, "first") for c in LABEL_FEATURES})
        .reset_index()
        .merge(sounds[["ses", *feats]], on="ses")
    )
    rows, preds = [], {}
    for name, cols in (("A", feats), ("B", feats + LABEL_FEATURES)):
        for method, make in (("ridge", ridge), ("rastgele orman", forest)):
            r2, mae, pred = evaluate(make, cells[cols], cells.hosluk.to_numpy(), cells.cift.to_numpy())
            rows.append({"model": name, "yontem": method, "n": len(cells), "r2": r2, "mae": mae})
            preds[(name, method)] = pred

    err_a = (preds[("A", "ridge")] - cells.hosluk) ** 2
    err_b = (preds[("B", "ridge")] - cells.hosluk) ** 2
    by_pair = pd.DataFrame({"cift": cells.cift, "a": err_a, "b": err_b}).groupby("cift").mean()
    b_better = int((by_pair.b < by_pair.a).sum())

    c = delta[["ses", "cift", "delta"]].merge(sounds[["ses", *feats]], on="ses")
    r2, mae, _ = evaluate(ridge, c[feats], c.delta.to_numpy(), c.cift.to_numpy())
    rows.append({"model": "C", "yontem": "ridge", "n": len(c), "r2": r2, "mae": mae})

    return {
        "scores": pd.DataFrame(rows),
        "b_better_pairs": b_better,
        "n_pairs": len(by_pair),
        "shap_c": linear_shap(c[feats], c.delta.to_numpy(), c.cift.to_numpy()),
        "shap_b": linear_shap(cells[feats + LABEL_FEATURES], cells.hosluk.to_numpy(), cells.cift.to_numpy()),
    }
