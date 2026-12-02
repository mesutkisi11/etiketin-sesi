# Etiketin Sesi

Aynı belirsiz sesi farklı isimlerle dinlettiğimizde insanların hoşluk/rahatsızlık puanı ne kadar değişiyor, bu değişimi sesin hangi akustik özellikleri büyütüp küçültüyor ve yapay zekâ bu "etiket etkisini" önceden tahmin edebilir mi?

Kişisel, açık kaynak bir araştırma projesi: yapay zekâyla gerçek bir araştırma yapıp süreci şeffafça göstermek. Süreç günlüğü: [docs/surec-gunlugu.md](docs/surec-gunlugu.md)

> Durum: **Faz 1 — uyaran hazırlığı.** Henüz veri toplanmadı; sonuç iddiası yok.
>
> **Etik:** Kurumsal etik kurul onayı yok, hakemli dergi yayını hedeflenmiyor. Şu korumalar her veri toplamada (ön eleme, değerlik anketi, pilot, ana deney) zorunlu ve deney uygulamasına gömülü: bilgilendirilmiş onam; deney sonunda gerçek amacın açıklanması (debriefing) ve veriyi geri çekme hakkı; kişisel tanımlayıcı veri toplanmaması (KVKK); 18 yaş altı katılımcı alınmaması; ses seviyesi ve pürüzlülük üst sınırı; rahatsızlık hissedenler için "atla / bitir" seçeneği. Ayrıntılar: [tasarım incelemesi, madde 5](docs/tasarim-incelemesi.md).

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
analysis/    hcu.py, power_sim.py, fake_data.py (sahte veri), report.py (tek komutla rapor)
experiment/  deney uygulaması (site/), hazirla.py, donustur.py
model/       predict.py — tahmin modelleri A/B/C ve SHAP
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

# 2. Deneye hazır hale getirme: 4 sn, mono, -33 LUFS, true peak ≤ -1 dBTP (darbeli sesler için tepe payı), 50 ms yumuşatma
python stimuli/mix_normalize.py prepare stimuli/raw stimuli/final

# 3. Akustik özellikler
python features/extract.py stimuli/final data/features.csv

# 4. Ön eleme anketinden nedensel belirsizlik (H_cu)
python analysis/hcu.py data/screening_coded.csv data/hcu.csv

# 5. Güç analizi (varsayımlar parametre olarak verilebilir)
python analysis/power_sim.py --sounds 40 --participants 90 120

# 6. Analiz hattı: önce sahte veriyle dene, gerçek veri gelince klasörü değiştir
python -m analysis.fake_data data/sahte
python -m analysis.report data/sahte reports/sahte      # rapor.md + figurler/
```

Deney uygulamasının üreteceği dosya biçimi `analysis/fake_data.py` dosyasının başında tanımlı.

```bash
# 7. Deney uygulaması (statik site: experiment/site)
python experiment/hazirla.py stimuli/final            # sesleri opak kodlarla siteye kopyala (--dev: test sesleri)
python -m http.server 8000 --directory experiment/site  # yerelde dene: /, /?mod=pilot, /?mod=degerlik
python experiment/donustur.py gonderimler.jsonl data/gercek   # toplanan veriyi analiz biçimine çevir
```

## Lisans

Kod [MIT](LICENSE) lisanslıdır. Veriler ve üretilen sesler CC BY 4.0 ile paylaşılacaktır. Sesler [Stable Audio Open](https://huggingface.co/stabilityai/stable-audio-open-1.0) ile üretilmiştir (Stability AI Community License).
