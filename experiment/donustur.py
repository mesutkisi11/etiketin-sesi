"""Turn collected submissions (one JSON object per line) into the CSV files analysis/report.py reads.

Sound and pair codes are mapped back to ses/cift/alpha with experiment/anahtar.csv.
Only mod == "ana" goes into ratings.csv; pilot and valence submissions get their own files.
kalite_gecti = headphone test passed and attention check passed (pre-registered primary sample).
The pilot rehearses 4 of the 8 pairs, so its trial phase is doubled to project the main session length.

Outputs in <out>:
    ratings.csv              per trial (format in analysis/fake_data.py, plus tanim, dinleme_sayisi)
    oturum.csv               per participant: phase durations (s), headphone score, demographics
    inanc.csv                end-of-session belief question per labeled pair
    tanima_yanitlari.csv     free identification of unlabeled sounds -> code, then analysis/hcu.py
    etiket_degerlik.csv      valence survey
    pilot_tanima.csv         pilot part 1 (identification, single source, discomfort)

Example:
    python experiment/donustur.py data/gercek/gonderimler.jsonl data/gercek
"""

import argparse
import json
from pathlib import Path

import pandas as pd

KEY = Path(__file__).resolve().parent / "anahtar.csv"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()

    key = pd.read_csv(KEY)
    sounds = key.set_index("kod")
    pair_names = key.drop_duplicates("cift_kod").set_index("cift_kod").cift
    lines = [ln for ln in args.src.read_text(encoding="utf-8").splitlines() if ln.strip()]
    subs = [json.loads(ln) for ln in lines]

    trials, sessions, belief, ident, valence, pilot = [], [], [], [], [], []
    for s in subs:
        pid = s["katilimci"]
        if s["mod"] == "degerlik":
            valence += [{"katilimci": pid, **p} for p in s.get("puanlar", [])]
            continue
        hp = s.get("kulaklik", {})
        quality = int(bool(hp.get("gecti")) and bool(s.get("dikkat_gecti")))
        sessions.append(
            {
                "katilimci": pid,
                "mod": s["mod"],
                "tarih": s["tarih"],
                "bitirme": s["bitirme"],
                "daha_once": s.get("daha_once"),
                "kulaklik_puan": hp.get("puan"),
                "kulaklik_deneme": hp.get("deneme"),
                "dikkat_gecti": s.get("dikkat_gecti"),
                "kalite_gecti": quality,
                "deneme_sayisi": len(s.get("denemeler", [])),
                **{f"sure_{k}": v for k, v in s.get("sureler", {}).items()},
                **s.get("demografi", {}),
            }
        )
        for t in s.get("tanima", []):
            pilot.append(
                {"katilimci": pid, "ses": sounds.loc[t["kod"], "ses"], **{k: v for k, v in t.items() if k != "kod"}}
            )
        belief += [
            {"katilimci": pid, "cift": pair_names[b["cift"]], "etiket": b["etiket"], "puan": b["puan"]}
            for b in s.get("inanc", [])
        ]
        if s["mod"] != "ana":
            continue
        for t in s.get("denemeler", []):
            snd = sounds.loc[t["kod"]]
            trials.append(
                {
                    "katilimci": pid,
                    "sira": t["sira"],
                    "ses": snd.ses,
                    "cift": snd.cift,
                    "alpha": snd.alpha,
                    "kosul": t["kosul"],
                    "etiket": t["etiket"],
                    "hosluk": t["hosluk"],
                    "atlandi": t["atlandi"],
                    "sure_ms": t["sure_ms"],
                    "veri_kullanilmasin": 0,
                    "kalite_gecti": quality,
                    "tanim": t["tanim"],
                    "dinleme_sayisi": t["dinleme_sayisi"],
                }
            )
            if t["kosul"] == "yok" and t["tanim"]:
                ident.append({"sound_id": snd.ses, "participant_id": pid, "yanit": t["tanim"]})

    args.out.mkdir(parents=True, exist_ok=True)
    outputs = {
        "ratings.csv": trials,
        "oturum.csv": sessions,
        "inanc.csv": belief,
        "tanima_yanitlari.csv": ident,
        "etiket_degerlik.csv": valence,
        "pilot_tanima.csv": pilot,
    }
    for name, rows in outputs.items():
        if rows:
            pd.DataFrame(rows).to_csv(args.out / name, index=False)
    done = [x for x in sessions if x["mod"] == "ana"]
    print(
        f"{len(subs)} gönderim: ana {len(done)}, pilot {sum(x['mod'] == 'pilot' for x in sessions)}, "
        f"değerlik {len({v['katilimci'] for v in valence})}"
    )
    pilots = [x for x in sessions if x["mod"] == "pilot" and x.get("sure_denemeler")]
    for label, minutes in (
        ("Ana oturum süresi", [x.get("sure_toplam") for x in done]),
        (
            "Pilottan kestirilen ana oturum süresi",
            [x["sure_toplam"] - x.get("sure_pilot_tanima", 0) + x["sure_denemeler"] for x in pilots],
        ),
    ):
        total = pd.Series(minutes, dtype=float).dropna() / 60
        if len(total):
            print(
                f"{label} (dk): medyan {total.median():.1f}, %90 {total.quantile(0.9):.1f}, "
                f"en uzun {total.max():.1f}, 12 dk üstü {int((total > 12).sum())}/{len(total)}"
            )


if __name__ == "__main__":
    main()
