# Etiketin Sesi

Aynı belirsiz sesi farklı isimlerle dinlettiğimizde insanların hoşluk/rahatsızlık puanı ne kadar değişiyor, bu değişimi sesin hangi akustik özellikleri büyütüp küçültüyor ve yapay zekâ bu "etiket etkisini" önceden tahmin edebilir mi?

> Durum: **Faz 0 — hazırlık.** Henüz veri toplanmadı; sonuç iddiası yok.
>
> ⚠️ **Veri toplamadan önce etik kurul onayı gereklidir.** Bu, ön eleme anketi, etiket değerlik anketi ve pilot dahil, insan katılımcıyla yapılan her adım için geçerlidir. Deneyde kasıtlı olarak yanlış etiketler (aldatma) kullanıldığından deney sonunda bilgilendirme (debriefing) zorunludur.

## Hipotezler

- **H1:** Aynı ses olumlu etiketle olumsuz etikete göre daha hoş bulunur.
- **H2:** Etiket etkisi, belirsizliği yüksek seslerde daha büyüktür. Belirsizlik, anlamsal morf düzeyiyle *manipüle edilir* ve H_cu ile ölçülür.
- **H3:** Çok keskin/pürüzlü seslerde etiket etkisi sınırlıdır.
- **H4:** Akustik özelliklere etiket bilgisi eklemek tahmini iyileştirir; bir model, hangi seslerin etikete duyarlı olduğunu tahmin edebilir.

Tasarım gerekçeleri ve v1 planına yapılan değişiklikler: [docs/tasarim-incelemesi.md](docs/tasarim-incelemesi.md)

## Depo yapısı

```
stimuli/     prompts.yaml, generate.py (anlamsal morf), mix_normalize.py
features/    extract.py — MoSQITo + librosa akustik özellikler
analysis/    hcu.py (nedensel belirsizlik), power_sim.py (güç analizi)
experiment/  web tabanlı deney uygulaması (Faz 2)
model/       tahmin modelleri ve SHAP (Faz 4)
data/        anonim veriler
paper/       makale taslağı ve figürler
docs/        tasarım notları
```

## Kurulum

Python 3.12+ ve (üretim için) CUDA destekli bir GPU gerekir.

```bash
python -m venv .venv
.venv/Scripts/activate          # Windows; macOS/Linux: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements.txt
```

Stable Audio Open erişimi kısıtlı bir modeldir: [model sayfasında](https://huggingface.co/stabilityai/stable-audio-open-1.0) lisansı kabul edin, ardından `hf auth login` ile giriş yapın.

## Kullanım

```bash
# 1. Uyaran üretimi: her çift için 5 morf düzeyi × 10 tohum
python stimuli/generate.py --alphas 0 0.25 0.5 0.75 1 --seeds 10 --out stimuli/raw

# 2. Deneye hazır hale getirme: 4 sn, mono, -30 LUFS (darbeli sesler için tepe payı), 50 ms yumuşatma
python stimuli/mix_normalize.py prepare stimuli/raw stimuli/final

# 3. Akustik özellikler
python features/extract.py stimuli/final data/features.csv

# 4. Ön eleme anketinden nedensel belirsizlik (H_cu)
python analysis/hcu.py data/screening_coded.csv data/hcu.csv

# 5. Güç analizi (varsayımlar parametre olarak verilebilir)
python analysis/power_sim.py --sounds 24 40 --participants 120 240
```

## Lisans

Kod [MIT](LICENSE) lisanslıdır. Veriler ve üretilen sesler CC BY 4.0 ile paylaşılacaktır. Sesler [Stable Audio Open](https://huggingface.co/stabilityai/stable-audio-open-1.0) ile üretilmiştir (Stability AI Community License).
