"""One command from data folder to report: H1-H3 tests, label effect per sound, H4 models, figures.

Input folder (format in analysis/fake_data.py): ratings.csv, features.csv and, if available,
hcu.csv, etiket_degerlik.csv, geri_cekme.csv. If sahte_gercek.json is present the data is
synthetic: every title is marked and the report checks that the true values are recovered.

Primary test (to be pre-registered): crossed mixed model
    hosluk ~ L * (A + R + S + C(cift, Sum))
             + (1 + L | katilimci) + (1 + L | ses)     [variance components, uncorrelated]
    L = +0.5 positive / -0.5 negative / 0 no label; A = morph ambiguity; R, S = roughness, sharpness
    L x pair keeps L:R and L:S within pair: roughness varies mostly between the 8 pairs, so without it
    random pair-level differences in the label effect leak into H3 (seen on synthetic data).
    H1: L > 0    H2: L:A > 0    H3: L:R < 0          (Holm correction over the three)
Robustness: by-item delta = mean(pos) - mean(neg) per sound, OLS with pair fixed effects.

Example:
    python -m analysis.report data/sahte reports/sahte
"""

import argparse
import json
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.formula.api as smf  # noqa: E402
from scipy import stats  # noqa: E402
from statsmodels.stats.multitest import multipletests  # noqa: E402

from model import predict  # noqa: E402

LABEL_VALUE = {"olumlu": 0.5, "olumsuz": -0.5, "yok": 0.0}
INK, INK2, GRID, SURFACE, ACCENT, MUTED = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb", "#2a78d6", "#b5b4ae"

plt.rcParams.update(
    {
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK2,
        "axes.titlecolor": INK,
        "axes.titlesize": 11,
        "axes.grid": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "text.color": INK,
        "font.size": 10,
        "savefig.dpi": 160,
    }
)


def zscore(x):
    return (x - x.mean()) / x.std()


def load(src):
    ratings = pd.read_csv(src / "ratings.csv")
    log = {"katilimci_ham": ratings.katilimci.nunique()}

    withdrawn = set(ratings.loc[ratings.veri_kullanilmasin == 1, "katilimci"])
    if (src / "geri_cekme.csv").exists():
        withdrawn |= set(pd.read_csv(src / "geri_cekme.csv").katilimci)
    ratings = ratings[~ratings.katilimci.isin(withdrawn)]
    log["geri_cekilen"] = len(withdrawn)
    if "kalite_gecti" in ratings:
        log["kalite_eleme"] = ratings.loc[ratings.kalite_gecti == 0, "katilimci"].nunique()
        ratings = ratings[ratings.kalite_gecti == 1]
    log["atlanan_deneme"] = int(ratings.atlandi.sum())
    trials = ratings[ratings.atlandi == 0].dropna(subset=["hosluk"]).copy()
    log["katilimci_analiz"] = trials.katilimci.nunique()
    log["deneme_analiz"] = len(trials)

    features = pd.read_csv(src / "features.csv")
    features["ses"] = features.file.map(lambda f: Path(f).stem)
    sounds = trials.groupby("ses")[["cift", "alpha"]].first().reset_index().merge(features, on="ses")
    sounds["A"] = zscore(1 - (2 * sounds.alpha - 1).abs())
    sounds["R"] = zscore(sounds.roughness_asper)
    sounds["S"] = zscore(sounds.sharpness_acum)
    if (src / "hcu.csv").exists():
        hcu = pd.read_csv(src / "hcu.csv").rename(columns={"sound_id": "ses"})[["ses", "hcu_mm_bits"]]
        sounds = sounds.merge(hcu, on="ses", how="left")

    valence = pd.read_csv(src / "etiket_degerlik.csv") if (src / "etiket_degerlik.csv").exists() else None
    prior = valence.groupby("etiket").puan.mean() - 4 if valence is not None else pd.Series(dtype=float)

    trials["L"] = trials.kosul.map(LABEL_VALUE)
    trials["etiket_degerlik"] = trials.etiket.map(prior).fillna(0.0)
    trials["uyum"] = np.select(
        [trials.kosul == "olumlu", trials.kosul == "olumsuz"], [1 - trials.alpha, trials.alpha], 0.5
    )
    trials = trials.merge(sounds[["ses", "A", "R", "S"]], on="ses")
    return trials, sounds, valence, log


def mixed_model(trials):
    vc = {
        "katilimci": "0 + C(katilimci)",
        "katilimci_L": "0 + C(katilimci):L",
        "ses": "0 + C(ses)",
        "ses_L": "0 + C(ses):L",
    }
    model = smf.mixedlm(
        "hosluk ~ L * (A + R + S + C(cift, Sum))", trials, groups=np.ones(len(trials)), re_formula="0", vc_formula=vc
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = model.fit(method=["powell", "lbfgs"])
    terms = {"H1 etiket etkisi (L)": "L", "H2 belirsizlik × etiket (L:A)": "L:A", "H3 pürüzlülük × etiket (L:R)": "L:R"}
    ci = fit.conf_int()
    table = pd.DataFrame(
        {
            "hipotez": list(terms),
            "terim": list(terms.values()),
            "katsayi": [fit.params[t] for t in terms.values()],
            "alt": [ci.loc[t, 0] for t in terms.values()],
            "ust": [ci.loc[t, 1] for t in terms.values()],
            "p": [fit.pvalues[t] for t in terms.values()],
        }
    )
    table["p_holm"] = multipletests(table.p, method="holm")[1]
    extra = pd.DataFrame({"katsayi": fit.params, "alt": ci[0], "ust": ci[1], "p": fit.pvalues})
    return table, extra.loc[["L", "L:A", "L:R", "L:S", "A", "R", "S"]], bool(fit.converged)


def label_effect_per_sound(trials, sounds):
    rows = []
    for ses, g in trials.groupby("ses"):
        pos, neg = g.loc[g.kosul == "olumlu", "hosluk"], g.loc[g.kosul == "olumsuz", "hosluk"]
        va, vb = pos.var() / len(pos), neg.var() / len(neg)
        df = (va + vb) ** 2 / (va**2 / (len(pos) - 1) + vb**2 / (len(neg) - 1))
        half = stats.t.ppf(0.975, df) * np.sqrt(va + vb)
        d = pos.mean() - neg.mean()
        rows.append(
            {"ses": ses, "delta": d, "alt": d - half, "ust": d + half, "n_olumlu": len(pos), "n_olumsuz": len(neg)}
        )
    return pd.DataFrame(rows).merge(sounds, on="ses")


def by_item_tests(delta):
    out = {"H1": stats.ttest_1samp(delta.delta, 0.0)}
    out["H1_d"] = delta.delta.mean() / delta.delta.std()
    formulas = {"H2": "delta ~ A + C(cift)", "H3": "delta ~ A + R + S + C(cift)"}
    if "hcu_mm_bits" in delta:
        delta = delta.assign(H=zscore(delta.hcu_mm_bits))
        formulas |= {"H2_hcu": "delta ~ H + C(cift)", "manipulasyon": "hcu_mm_bits ~ A + C(cift)"}
    for key, formula in formulas.items():
        out[key] = smf.ols(formula, delta).fit(cov_type="HC3")
    return out


def coef_line(fit, term):
    lo, hi = fit.conf_int().loc[term]
    return f"{fit.params[term]:+.3f} [{lo:+.3f}, {hi:+.3f}], p = {fit.pvalues[term]:.4f}"


def fig_by_alpha(delta, col, ylabel, title, path):
    fig, ax = plt.subplots(figsize=(6.4, 4))
    for _, g in delta.sort_values("alpha").groupby("cift"):
        ax.plot(g.alpha, g[col], color=MUTED, lw=1.2)
    m = delta.groupby("alpha")[col].agg(["mean", "sem", "count"])
    half = stats.t.ppf(0.975, m["count"] - 1) * m["sem"]
    ax.fill_between(m.index, m["mean"] - half, m["mean"] + half, color=ACCENT, alpha=0.15, lw=0)
    ax.plot(m.index, m["mean"], color=ACCENT, lw=2.4, marker="o", ms=8, mec=SURFACE, mew=2)
    if col == "delta":
        ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0\nolumlu uç", "0.25", "0.5\nen belirsiz", "0.75", "1\nolumsuz uç"])
    ax.set_xlabel("Morf düzeyi (α)")
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", pad=20)
    ax.text(0, 1.02, "gri: tek çift · mavi: ortalama ve %95 GA", transform=ax.transAxes, fontsize=8, color=INK2)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_coefs(table, title, path):
    t = table.iloc[::-1]
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    y = np.arange(len(t))
    ax.hlines(y, t.alt, t.ust, color=ACCENT, lw=2)
    ax.plot(t.katsayi, y, "o", color=ACCENT, ms=8, mec=SURFACE, mew=2)
    ax.axvline(0, color=INK2, lw=1)
    ax.set_yticks(y, t.index)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Katsayı (hoşluk puanı) ve %95 GA")
    ax.set_title(title, loc="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_scatter(delta, title, path):
    fig, ax = plt.subplots(figsize=(6.4, 4))
    ax.scatter(delta.roughness_asper, delta.delta, s=40, color=ACCENT, edgecolor=SURFACE, linewidth=1.5, zorder=3)
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xlabel("Pürüzlülük (asper, indeks)")
    ax.set_ylabel("Etiket etkisi Δ")
    ax.set_title(title, loc="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_models(scores, title, path):
    s = scores[scores.yontem == "ridge"]
    names = {"A": "A: akustik → puan", "B": "B: akustik + etiket → puan", "C": "C: akustik → Δ"}
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    y = np.arange(len(s))[::-1]
    ax.barh(y, s.r2, height=0.45, color=ACCENT)
    for yi, v in zip(y, s.r2, strict=True):
        ax.text(v + 0.01 if v >= 0 else 0.01, yi, f"{v:.2f}", va="center", fontsize=9, color=INK)
    ax.axvline(0, color=INK2, lw=1)
    ax.set_yticks(y, [names[m] for m in s.model])
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Çapraz doğrulama R² (bir çift dışarıda, ridge)")
    ax.set_title(title, loc="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_shap(shap, title, path):
    s = shap.head(8).iloc[::-1]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    y = np.arange(len(s))
    ax.barh(y, s.ort_abs_shap, height=0.45, color=ACCENT)
    ax.hlines(y, s.alt, s.ust, color=INK, lw=1.2)
    ax.set_yticks(y, s.ozellik)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Ortalama |SHAP| (çift bootstrap %95 aralığı)")
    ax.set_title(title, loc="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def md_table(df, floatfmt="{:.3f}"):
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(floatfmt.format(v) if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    truth_file = args.src / "sahte_gercek.json"
    truth = json.loads(truth_file.read_text(encoding="utf-8")) if truth_file.exists() else None
    tag = "SAHTE VERİ · " if truth else ""
    figs = args.out / "figurler"
    figs.mkdir(parents=True, exist_ok=True)

    trials, sounds, valence, log = load(args.src)
    print(f"{log['katilimci_analiz']} katılımcı, {log['deneme_analiz']} deneme. Karışık model kuruluyor (~1-2 dk)...")
    primary, coefs, converged = mixed_model(trials)
    delta = label_effect_per_sound(trials, sounds)
    item = by_item_tests(delta)
    models = predict.run(trials, sounds, delta)

    delta.to_csv(args.out / "etiket_etkisi_ses_basina.csv", index=False)
    primary.to_csv(args.out / "ana_testler.csv", index=False)
    models["scores"].to_csv(args.out / "model_skorlari.csv", index=False)
    models["shap_c"].to_csv(args.out / "shap_model_c.csv", index=False)

    fig_by_alpha(
        delta,
        "delta",
        "Etiket etkisi Δ (olumlu − olumsuz)",
        f"{tag}Etiket etkisi morf düzeyine göre",
        figs / "delta_morf.png",
    )
    if "hcu_mm_bits" in delta:
        fig_by_alpha(
            delta,
            "hcu_mm_bits",
            "H_cu (bit, Miller–Madow)",
            f"{tag}Manipülasyon kontrolü: belirsizlik",
            figs / "hcu_morf.png",
        )
    fig_coefs(coefs, f"{tag}Karışık model: etiketle ilgili katsayılar", figs / "katsayilar.png")
    fig_scatter(delta, f"{tag}H3: pürüzlülük ve etiket etkisi", figs / "h3_puruzluluk.png")
    fig_models(models["scores"], f"{tag}H4: tahmin modelleri", figs / "modeller.png")
    fig_shap(models["shap_c"], f"{tag}Model C: etiket duyarlılığını ne belirliyor?", figs / "shap_model_c.png")

    lines = [f"# {tag}Etiketin Sesi — analiz raporu", ""]
    if truth:
        lines += [
            "> **Bu rapor sahte (simüle) veriyle üretildi.** Sayılar gerçek bir bulgu değildir; "
            "yalnızca analiz hattının doğru çalıştığını gösterir.",
            "",
        ]
    lines += [
        "## Veri",
        f"- Katılımcı: {log['katilimci_ham']} (ham) → {log['katilimci_analiz']} (analiz). "
        f"Geri çekilen: {log['geri_cekilen']}"
        + (f", kalite elemesi: {log['kalite_eleme']}" if "kalite_eleme" in log else ""),
        f"- Analize giren deneme: {log['deneme_analiz']}; atlanan: {log['atlanan_deneme']}",
        f"- Ses: {len(sounds)} ({sounds.cift.nunique()} çift × {sounds.alpha.nunique()} morf düzeyi)",
        "",
        "## Ana testler (karışık etkiler modeli)",
        "`hosluk ~ L × (A + R + S + çift) + (1 + L | katılımcı) + (1 + L | ses)` · "
        + ("model yakınsadı" if converged else "**UYARI: model yakınsamadı**"),
        "",
        md_table(primary.drop(columns="terim")),
        "",
        "![](figurler/katsayilar.png)",
        "",
        "## Sağlamlık: ses başına etiket etkisi (Δ)",
        f"- H1: ortalama Δ = {delta.delta.mean():+.3f}, t({len(delta) - 1}) = {item['H1'].statistic:.2f}, "
        f"p = {item['H1'].pvalue:.4f}, ses düzeyinde d = {item['H1_d']:.2f}",
        f"- H2 (Δ ~ belirsizlik + çift): {coef_line(item['H2'], 'A')}",
        f"- H3 (Δ ~ belirsizlik + pürüzlülük + keskinlik + çift), pürüzlülük: {coef_line(item['H3'], 'R')}",
    ]
    if "H2_hcu" in item:
        lines += [
            f"- H2, ölçülen H_cu ile: {coef_line(item['H2_hcu'], 'H')}",
            f"- Manipülasyon kontrolü (H_cu ~ morf belirsizliği + çift): {coef_line(item['manipulasyon'], 'A')}",
        ]
    lines += ["", "![](figurler/delta_morf.png)", ""]
    if "hcu_mm_bits" in delta:
        lines += ["![](figurler/hcu_morf.png)", ""]
    lines += ["![](figurler/h3_puruzluluk.png)", ""]

    if valence is not None:
        v = valence.groupby("etiket").puan.agg(["mean", "count"]).rename(columns={"mean": "ortalama", "count": "n"})
        lines += ["## Etiket değerlik anketi (1–7, ses dinlemeden)", "", md_table(v.reset_index()), ""]

    s = models["scores"]
    r2 = s[s.yontem == "ridge"].set_index("model").r2
    lines += [
        "## H4: tahmin modelleri (bir çift dışarıda çapraz doğrulama)",
        "",
        md_table(s),
        "",
        f"- B − A (ridge) R² farkı: {r2['B'] - r2['A']:+.3f}; B, {models['n_pairs']} çiftin "
        f"{models['b_better_pairs']}'inde daha düşük hata verdi.",
        "",
        "![](figurler/modeller.png)",
        "",
        "![](figurler/shap_model_c.png)",
        "",
    ]

    if truth:
        dt = pd.Series(truth["delta_true"])
        d = delta.set_index("ses").delta.reindex(dt.index)
        withdrawn_out = not set(truth["withdrawn"]) & set(trials.katilimci)
        lines += [
            "## Sahte veri kontrolü: gerçek değerler geri bulunuyor mu?",
            f"- Bu örneklemdeki gerçek ortalama Δ: {dt.mean():+.3f}; model L katsayısı: {primary.katsayi[0]:+.3f}; "
            f"ses başına ortalama Δ: {delta.delta.mean():+.3f}. "
            "1–7 ölçeğine yuvarlama ve kırpma küçük bir küçülme yaratır.",
            f"- Ses başına tahmin edilen ve gerçek Δ arasındaki korelasyon: r = {np.corrcoef(d, dt)[0, 1]:.2f}",
            f"- Gerçek parametreler: β = {truth['params']['beta']}, "
            f"γ = {truth['params']['gamma']} (belirsizliğin 1 SS'si başına), "
            f"η = {truth['params']['eta']} (pürüzlülüğün 1 SS'si başına)",
            f"- Geri çekilen katılımcılar analizden çıkarıldı: {'evet' if withdrawn_out else 'HAYIR — HATA'}",
            "",
        ]

    (args.out / "rapor.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
