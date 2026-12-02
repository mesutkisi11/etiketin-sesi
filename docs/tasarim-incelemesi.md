# Tasarım İncelemesi — v1 belgesine itiraz ve eklemeler

*2 Aralık 2026 · "Etiketin Sesi — Literatür Taraması ve Yol Haritası" v1 üzerine*

v1 belgesi sağlam: soru net, literatür doğru yere oturtulmuş, "dürüst not" tam olması gereken tonda. Aşağıdakiler, **veri toplanmadan önce** düzeltilmezse sonradan düzeltilemeyecek noktalar. Önem sırasına göre dizildi. Sayısal iddialar `analysis/power_sim.py` ile üretildi; varsayımlar değiştirilerek yeniden çalıştırılabilir.

---

## A. Kritik — veri toplamadan önce mutlaka

### 1. H2 için 24 ses yetmiyor (güç analizi)

H2 (belirsizlik × etiket) bir **ses düzeyi** hipotezi: her sesin bir Δ'sı ve bir H_cu'su var, test bu iki değer arasındaki ilişki. Bu yüzden gücü belirleyen asıl sayı katılımcı sayısı değil, **ses sayısı**. Katılımcı eklemek her sesin Δ tahminini netleştirir ama sesler arasındaki açıklanamayan farkı (σ_w) azaltmaz (Westfall, Kenny & Judd, 2014).

Simülasyon (β = 0.6 puan ortalama etiket etkisi, H_cu güvenirliği 0.8, 1000 tekrar):

| γ (H_cu'nun 1 SS'si başına Δ artışı) | Katılımcı | 24 ses | 32 ses | 40 ses | 48 ses |
|---|---|---|---|---|---|
| 0.15 (küçük) | 120 | **0.29** | 0.39 | 0.48 | 0.54 |
| 0.15 (küçük) | 240 | 0.36 | 0.46 | 0.58 | 0.66 |
| 0.25 (orta) | 120 | **0.60** | 0.76 | 0.84 | 0.90 |
| 0.25 (orta) | 240 | 0.73 | 0.84 | 0.93 | 0.95 |

H1 (genel etiket etkisi) her senaryoda ~%100 güçte. Ama etiket etkisi küçük çıkarsa (β = 0.25), 24 ses ve 120 katılımcıyla H1'in gücü bile **0.72**'ye düşüyor.

**Öneri:** Madde 2'deki morf tasarımıyla ses sayısını **40'a** çıkarmak: 8 çift × 5 morf düzeyi (α = 0, .25, .5, .75, 1). Katılımcı başına süre ~32'den ~48 dinlemeye çıkar; 4 saniyelik seslerle bu hâlâ 15–20 dakikalık bir deney.

### 2. Belirsizliği ölçmek yerine *manipüle etmek*: anlamsal morf

v1'de H_cu yalnızca ölçülüyor, yani H2 korelasyonel. Belirsiz sesler başka açılardan da farklı olabilir (ör. daha gürültülü, daha az tonal); bu durumda "belirsizlik etiket etkisini büyütüyor" sonucu karıştırıcıya açık kalır.

Stable Audio Open'ın metin kodlayıcısı (T5) üzerinden iki promptun gömmesi arasında ara değer alınabilir: α = 0 saf "yağmur", α = 1 saf "kızartma", α = 0.5 ise model için anlamsal olarak tam ortada bir ses. Aynı tohum (seed) kullanıldığı için başlangıç gürültüsü sabit kalır; değişen yalnızca anlamsal koşullama olur. `stimuli/generate.py` bunu uyguluyor.

Kazanç:
- Belirsizlik **deneysel bir değişken** olur. H2 korelasyondan nedensel teste dönüşür ve bu, tezin en güçlü cümlesi olur.
- Çift içi karşılaştırmada ses kaynağı sabit tutulur (çift sabit etkisi), karıştırıcılar azalır.
- v1'deki "kontrollü belirsiz uyaran üretme yöntemi" katkısı, somut ve yeni bir yönteme dönüşür.

H_cu ön eleme anketinde **yine ölçülmeli**: α'nın gerçekten algılanan belirsizliği artırıp artırmadığı (manipülasyon kontrolü) ancak böyle gösterilir. Beklenti, H_cu'nun α = 0.5 civarında tepe yapması.

### 3. Dalga biçimi karıştırma belirsizlik değil, "iki ses birden" üretir

v1'deki (b) yöntemi, iki sesi %25/%50/%75 oranında toplamak. İşitsel sahne analizi (Bregman, 1990), dinleyicinin bu karışımı çoğu zaman **iki ayrı kaynak** olarak duyacağını öngörür: "hem yağmur hem kızartma". Bu durumda belirsizlik artmaz; sadece "iki şey birden" duyulur, H_cu ise yapay olarak yükselir.

**Öneri:** Ana uyaranlar anlamsal morf (madde 2) olsun. Dalga biçimi karışımı yalnızca bir karşılaştırma koşulu olarak kalabilir (`stimuli/mix_normalize.py mix`). Ön eleme anketine "Bu ses tek bir kaynaktan mı geliyor gibi?" (1–7) sorusu eklenmeli. Doku seslerinde (yağmur, dere, rüzgar) alternatif bir yöntem, McDermott & Simoncelli'nin (2011) doku istatistikleriyle sentezidir.

### 4. Çift içi taşınma (carryover)

40 sesli tasarımda bir katılımcı aynı çiftten birden fazla ses duyar. Bir sesi "yağmur" etiketiyle, aynı çiftin başka bir morfunu "kızartma" etiketiyle duyarsa iki şey olur: etiketin yanlış olabileceğini fark eder ve ilk etiket sonraki sesin algısını belirler. v1'deki rastgele atama ("bir kişi aynı sesi iki farklı isimle duymaz") aynı *çift* için bu sorunu çözmüyor.

**Öneri:** Etiket koşulu **çift düzeyinde** atansın. Her katılımcı, bir çiftin tüm morflarını aynı koşulda duyar (o çift için hep "yağmur", hep "kızartma" ya da hep etiketsiz). Çift–koşul eşleşmesi katılımcılar arasında Latin karesiyle dengelenir, çiftler araya karıştırılarak sunulur. Etiket etkisi yine her ses için katılımcılar arası karşılaştırmayla kestirilir.

### 5. Etik kurul onayı kritik yolda

v1, etik kurulu yalnızca "hakemli dergi için" anıyor. Ama bu bir **bitirme projesi** ve insan katılımcıdan veri toplanıyor; üstelik bir **aldatma** unsuru var (bazı etiketler kasıtlı olarak yanlış). Çoğu üniversitede danışmanın onayı ve etik kurul izni **ön eleme anketi ve pilot dahil** her veri toplamadan önce gerekir. Kurul toplantıları aylık ya da daha seyrek olabilir.

**Öneri:** Danışmanla görüşme ve kurul başvurusu **Faz 0'a** taşınsın. Kurulun takvimini bölüm sekreterliğinden öğrenmek, tüm zaman çizelgesini belirleyecek ilk adım.

### 6. Etiketlerin olumlu/olumsuz olduğu varsayılmamalı

"Kızartma" birçok kişi için iştah açıcı, hoş bir ses; "alkış" ile "dolu" arasındaki fark da kişiden kişiye değişir. Etiketin değerliği (valence) varsayılırsa Δ'nın büyüklüğü etiket seçimine bağlı kalır.

**Öneri:** Ayrı ve kısa bir **etiket norm anketi**: katılımcı ses duymadan yalnızca etiketi okur ve "Bu sesin nasıl olacağını hayal edin: ne kadar hoş?" sorusunu (1–7) yanıtlar. Modelde ikili olumlu/olumsuz yerine bu sürekli **etiket önseli** kullanılır: hoşluk ~ etiket_önseli × belirsizlik. Etiket etkisinin önselle orantılı ölçeklenip ölçeklenmediği de ayrı bir bulgu olur.

---

## B. Önemli — yöntem kalitesi

### 7. Psikoakustik ölçümler kalibrasyon ister
MoSQITo sinyali **Pascal** cinsinden bekler; dijital ±1 değerleri doğrudan verilirse sone, acum ve asper değerleri anlamsız olur. Pürüzlülük ve keskinlik seviyeye doğrusal olmayan biçimde bağlıdır. `features/extract.py` tek bir sabit kalibrasyon kullanıyor: hedef seviyedeki bir klip 65 dB SPL'de çalıyor kabul ediliyor. Bu kabul raporda belirtilmeli. Doğrulama: %100 AM'li, 70 Hz modülasyonlu 1 kHz ton bu kalibrasyonla **1.14 asper** verdi. Tanım gereği 60 dB'de 1 asper olduğundan değer tutarlı.

**Hedef seviye -23'ten -30 LUFS'a indirildi (2 Aralık 2026).** İlk morf testinde yağmur sesleri -23 LUFS'ta +4.2 dBFS'ye kadar tepe yaptı, yani kırpıldı. Bunun nedeni, darbeli seslerde tepe ile ortalama seviye arasındaki farkın (crest faktörü) 19–28 dB olması. Seviyeyi indirmek sesin biçimini değiştirmez; sınırlayıcı (limiter) kullanılmadı. Hazırlık betiği artık kırpılacak bir dosyayı yazmıyor.

### 8. MoSQITo'da dalgalanma gücü yok
v1 bu metriğin MoSQITo ile ölçüleceğini varsayıyor, ama MoSQITo 1.2.1'de bu metrik bulunmuyor (doğrulandı). `features/extract.py`, zamana bağlı loudness'ın modülasyon spektrumunu Zwicker'in 4 Hz'de tepe yapan ağırlığıyla birleştiren bir **vekil** (`fluct_index`) hesaplıyor. 4 Hz AM tonda 4.65, sabit tonda ~0 çıkıyor. Raporda "vacil" değil, **indeks** olarak geçmeli.

### 9. Sunum mono olmalı
Üretilen stereo seslerin uzamsal ipuçları birbirinden farklı. Bu fark hem hoşluğu hem tanımayı etkileyen ama kontrol edilmeyen bir değişken olur. Hazırlık betiği varsayılan olarak mono'ya çeviriyor ve iki kulağa aynı sinyali veriyor.

### 10. H_cu kodlaması şeffaf olmalı
Serbest Türkçe yanıtların ("galiba bir şey kızarıyor", "cızırtı") kategorilere dönüştürülmesi analizin en öznel adımı. Öneriler:
- Önceden yazılmış bir **kodlama kılavuzu** hazırlanmalı.
- İki bağımsız kodlayıcı çalışmalı ve **Cohen's κ** raporlanmalı. Bir LLM üçüncü kodlayıcı olabilir, ama bu açıkça yazılmalı.
- 15–20 kişiyle düz entropi tahmini aşağı yanlı olduğu için **Miller–Madow** düzeltmesi de raporlanmalı (`analysis/hcu.py` ikisini birden veriyor).
- "Bilmiyorum" yanıtlarının nasıl kodlanacağı önceden kararlaştırılmalı.

### 11. Ön elemeye katılanlar ana deneye katılmamalı
Ön elemede sesleri etiketsiz dinleyip ne olduklarını yazan kişiler, ana deneye gelmeden her ses için kendi etiketlerini oluşturmuş olur.

### 12. "Etikete inanç" sorusu manipülasyonu zayıflatabilir
Her denemeden sonra "Bu ses gerçekten söylenen şey miydi?" diye sormak, katılımcıya etiketlerin yanlış olabileceğini öğretir. Şüphe denemeler boyunca birikir ve etiket etkisi zamanla söner. **Öneri:** Bu soru yalnızca denemelerin rastgele ~%25'inde ya da deney sonunda sorulsun; analizde deneme sırası × etiket etkileşimine bakılsın.

### 13. Ölçek: kaydırıcı ya da ordinal model
1–7 puan sıralı (ordinal) bir veridir. İki seçenek var: (a) 0–100 kaydırıcı (VAS) kullanmak, ki bu ML modelleri için de daha fazla çözünürlük sağlar; (b) Likert'te kalıp kümülatif bağlantılı karışık model (`ordinal::clmm` ya da `brms`) ile analiz etmek. Ön kayıtta hangisinin seçildiği belirtilmeli.

### 14. ML tarafında veri sızıntısı ve küçük örneklem
- **Gruplama:** Aynı çiftin morfları aynı kaynak sesleri paylaşır. "Ses bazında dışarıda bırak" çapraz doğrulaması sızıntıya açık; doğrusu **çift bazında dışarıda bırak** (`GroupKFold`, grup = çift).
- **Model C'nin verisi çok küçük:** 40 Δ değeri var. Rastgele orman ve gradyan artırma bu veride ezberler; ridge ile sınırlı kalınmalı. SHAP sonuçları belirsizlik aralıklarıyla verilmeli ve iddialı yorumlardan kaçınılmalı.
- **CLAP İngilizce:** Etiket–ses uyumu için Türkçe etiketlerin İngilizce karşılıkları kullanılmalı; bu durum raporda belirtilmeli.

### 15. H2 ile H3 iç içe geçebilir
Çok keskin ya da pürüzlü sesler (tırnak kazıma) aynı zamanda daha az belirsiz olabilir; bu durumda iki hipotezin etkileri birbirinden ayrılamaz. İkisi aynı modelde birlikte yer almalı: Δ ~ belirsizlik + keskinlik + pürüzlülük. Morf tasarımı burada da yardımcı olur, çünkü çift içinde akustik özellikler yumuşak biçimde değişir.

### 16. Kulaklık testi: Huggins perdesi
Woods ve ark.'nın (2017) karşı faz testi yaygın, ama Milne ve ark. (2021), dikotik perdeye (Huggins) dayalı testin hoparlörle geçilmesinin çok daha zor olduğunu gösterdi. İkisinin birlikte kullanılması en sağlam seçenek.

---

## C. Pratik notlar

- **Yerel GPU yeterli olabilir:** Makinede RTX 4060 (8 GB) var. Stable Audio Open fp16'da muhtemelen bu belleğe sığar; Colab yalnızca yedek seçenek. Faz 0'da test edilecek.
- **Model erişimi:** `stabilityai/stable-audio-open-1.0` Hugging Face'te erişimi kısıtlı (gated) bir model. Model sayfasında lisansı kabul etmek ve `hf auth login` ile giriş yapmak gerekiyor. Lisans: Stability AI Community License. Hangi seslerin yapay zekayla üretildiği raporda açıkça belirtilmeli.
- **Ön kayıt:** `power_sim.py` çıktıları ve seçilen parametreler OSF ön kaydına eklenmeli.
- **Kaynakça:** Cox (2008) ve Edelstein (2020) künyeleri v1'de işaretli; orijinallerinden doğrulanacak.

---

## Güncellenmiş Faz 0 (25 Ocak'a kadar)

1. **Danışman görüşmesi + etik kurul takvimini öğrenme** *(yeni, kritik yol)*
2. Bu incelemedeki kritik maddeler (1–6) üzerine karar
3. Hugging Face lisans onayı + yerel GPU'da ilk üretim denemesi (1 çift × 5 α × 2 tohum)
4. Üretilen morfları dinleme: α = 0.5 gerçekten "arada" mı duyuluyor?
5. Heller & Smith (2022) makalesini okuma
6. GitHub deposunu açma

---

## Ek kaynaklar

- Bregman, A. S. (1990). *Auditory Scene Analysis.* MIT Press.
- McDermott, J. H., & Simoncelli, E. P. (2011). Sound texture perception via statistics of the auditory periphery. *Neuron, 71*(5), 926–940.
- Miller, G. A. (1955). Note on the bias of information estimates. *Information Theory in Psychology.*
- Milne, A. E., ve ark. (2021). An online headphone screening test based on dichotic pitch. *Behavior Research Methods, 53*, 1551–1562.
- Westfall, J., Kenny, D. A., & Judd, C. M. (2014). Statistical power and optimal design in experiments in which samples of participants respond to samples of stimuli. *JEP: General, 143*(5), 2020–2045.
- Woods, K. J. P., Siegel, M. H., Traer, J., & McDermott, J. H. (2017). Headphone screening to facilitate web-based auditory experiments. *Attention, Perception, & Psychophysics, 79*, 2064–2072.
