"""Build a blind listening page from prepared clips.

Clips are copied under random codes so that file names reveal neither method nor level.
The code-to-clip key is written next to the copies; do not open it before listening.
The page asks, per clip, a rain(0)-frying(100) slider and a naturalness rating (1-7),
then lets the listener download the answers as CSV.

Example:
    python stimuli/make_blind_test.py stimuli/test_morf stimuli/test_morf/kor --pattern "crackle_*.wav"
"""

import argparse
import json
import random
import shutil
from pathlib import Path

import pandas as pd

PAGE = """<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<title>Kör Dinleme</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 620px; margin: 32px auto; padding: 0 16px;
         background: #f7f7f5; color: #222; }
  .box { background: #fff; border: 1px solid #ddd; border-radius: 10px; padding: 20px; margin: 16px 0; }
  h1 { font-size: 22px; } .muted { color: #666; } .warn { background: #fff7e6; border-color: #f0c36d; }
  button { font-size: 16px; padding: 10px 16px; border-radius: 8px; border: 1px solid #2b7a4b;
           background: #2b7a4b; color: #fff; cursor: pointer; margin: 4px 4px 4px 0; }
  button.ghost { background: #fff; color: #2b7a4b; } button:disabled { opacity: .4; cursor: default; }
  input[type=range] { width: 100%; } .ends { display: flex; justify-content: space-between; font-size: 14px; }
  .scale { display: flex; gap: 6px; flex-wrap: wrap; } .scale label { border: 1px solid #ccc; border-radius: 6px;
           padding: 6px 10px; cursor: pointer; } .scale input { margin-right: 4px; }
  .untouched::-webkit-slider-thumb { opacity: .25; } .untouched::-moz-range-thumb { opacity: .25; }
</style>
</head>
<body>
<h1>Kör dinleme</h1>
<div id="app"></div>
<script>
const CODES = __CODES__;
const DIR = __DIR__;
const order = CODES.map(c => [Math.random(), c]).sort((a, b) => a[0] - b[0]).map(x => x[1]);
const answers = [];
const app = document.getElementById("app");
let i = 0, audio = null, plays = 0, t0 = 0, touched = false;

function intro() {
  app.innerHTML = `<div class="box warn"><b>Önce ses seviyesi:</b> Bilgisayarın sesini kısık başlat, ilk sesi
    dinleyip rahat bir seviyeye getir ve sonra değiştirme. Başın ağrırsa ya da bir ses rahatsız ederse
    <b>Atla</b> düğmesini kullan veya testi bırak; yarım kalan cevaplar da indirilebilir.</div>
    <div class="box"><p>${order.length} kısa ses (4 sn) duyacaksın. Her biri için iki soru var.
    Sıra rastgele; sesin ne olduğu söylenmeyecek.</p><button onclick="trial()">Başla</button></div>`;
}

function trial() {
  if (i === Math.floor(order.length / 2) && !app.dataset.rested) {
    app.dataset.rested = "1";
    app.innerHTML = `<div class="box"><p><b>Mola.</b> Yarıya geldin. Kulaklığı çıkarıp biraz dinlen,
      hazır olunca devam et.</p><button onclick="trial()">Devam</button></div>`;
    return;
  }
  if (i >= order.length) return done();
  const code = order[i];
  plays = 0; touched = false; t0 = performance.now();
  audio = new Audio(DIR + code + ".wav");
  app.innerHTML = `<div class="box"><div class="muted">Ses ${i + 1} / ${order.length}</div>
    <p><button onclick="play()">▶ Dinle</button> <span class="muted" id="pc">henüz dinlenmedi</span></p>
    <p><b>1. Bu ses ne kadar yağmura, ne kadar kızartmaya benziyor?</b></p>
    <input type="range" id="s" min="0" max="100" value="50" class="untouched" oninput="touch()">
    <div class="ends"><span>0 = yağmur</span><span>100 = kızartma</span></div>
    <p><b>2. Ne kadar doğal duyuluyor?</b> (1 = hiç doğal değil, 7 = tamamen doğal)</p>
    <div class="scale">${[1,2,3,4,5,6,7].map(v =>
      `<label><input type="radio" name="n" value="${v}" onchange="check()">${v}</label>`).join("")}</div>
    <p><button id="next" onclick="save(false)" disabled>Sonraki</button>
    <button class="ghost" onclick="save(true)">Atla</button>
    <button class="ghost" onclick="done()">Bitir ve indir</button></p></div>`;
}

function play() {
  audio.currentTime = 0; audio.play(); plays++;
  document.getElementById("pc").textContent = plays + " kez dinlendi"; check();
}
function touch() { touched = true; document.getElementById("s").classList.remove("untouched"); check(); }
function check() {
  const n = document.querySelector('input[name="n"]:checked');
  document.getElementById("next").disabled = !(plays > 0 && touched && n);
}
function save(skipped) {
  if (audio) audio.pause();
  const n = document.querySelector('input[name="n"]:checked');
  answers.push({ kod: order[i], sira: i + 1, atlandi: skipped ? 1 : 0,
    yagmur_kizartma: skipped ? "" : document.getElementById("s").value,
    dogallik: skipped || !n ? "" : n.value, dinleme_sayisi: plays,
    sure_sn: ((performance.now() - t0) / 1000).toFixed(1) });
  i++; trial();
}
function done() {
  if (audio) audio.pause();
  const cols = ["kod", "sira", "atlandi", "yagmur_kizartma", "dogallik", "dinleme_sayisi", "sure_sn"];
  const csv = [cols.join(",")].concat(answers.map(a => cols.map(c => a[c]).join(","))).join("\\n");
  const url = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
  app.innerHTML = `<div class="box"><p><b>Teşekkürler.</b> ${answers.length} cevap kaydedildi.</p>
    <p><a id="dl" href="${url}" download="kor_dinleme_cevaplar.csv"><button>CSV'yi indir</button></a></p>
    <p class="muted">İndirilen dosyayı stimuli/test_morf/kor/ klasörüne koy.</p></div>`;
}
intro();
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("dst", type=Path)
    ap.add_argument("--pattern", default="*.wav")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    files = sorted(args.src.glob(args.pattern))
    rng = random.Random(args.seed)
    codes = [f"k{n:02d}" for n in rng.sample(range(10, 100), len(files))]
    args.dst.mkdir(parents=True, exist_ok=True)
    for f, code in zip(files, codes, strict=True):
        shutil.copyfile(f, args.dst / f"{code}.wav")
    pd.DataFrame({"kod": codes, "dosya": [f.name for f in files]}).to_csv(args.dst / "anahtar.csv", index=False)
    page = PAGE.replace("__CODES__", json.dumps(sorted(codes))).replace("__DIR__", json.dumps(args.dst.name + "/"))
    (args.dst.parent / "kor_dinle.html").write_text(page, encoding="utf-8")
    print(f"{len(files)} clips -> {args.dst} (key: anahtar.csv), page: {args.dst.parent / 'kor_dinle.html'}")


if __name__ == "__main__":
    main()
