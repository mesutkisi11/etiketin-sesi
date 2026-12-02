# Tasarım İncelemesi — v1 belgesine itiraz ve eklemeler

*2 Aralık 2026 · "Etiketin Sesi — Literatür Taraması ve Yol Haritası" v1 üzerine*

> **Kapsam (2 Aralık 2026 güncellemesi):** Bu, kişisel ve açık kaynak bir araştırma projesidir. Amaç, yapay zekâyla gerçek bir araştırma yapıp süreci şeffafça göstermektir. Sonuçlar GitHub, Medium ve LinkedIn'de paylaşılacak. Kurumsal etik kurul onayı alınmıyor ve hakemli dergi yayını hedeflenmiyor. Katılımcı korumaları ise zorunludur ve deney tasarımının parçasıdır (bkz. madde 5).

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
- Belirsizlik **deneysel bir değişken** olur. H2 korelasyondan nedensel teste dönüşür ve bu, çalışmanın en güçlü cümlesi olur.
- Çift içi karşılaştırmada ses kaynağı sabit tutulur (çift sabit etkisi), karıştırıcılar azalır.
- v1'deki "kontrollü belirsiz uyaran üretme yöntemi" katkısı, somut ve yeni bir yönteme dönüşür.

H_cu ön eleme anketinde **yine ölçülmeli**: α'nın gerçekten algılanan belirsizliği artırıp artırmadığı (manipülasyon kontrolü) ancak böyle gösterilir. Beklenti, H_cu'nun α = 0.5 civarında tepe yapması.

### 3. Dalga biçimi karıştırma belirsizlik değil, "iki ses birden" üretir

v1'deki (b) yöntemi, iki sesi %25/%50/%75 oranında toplamak. İşitsel sahne analizi (Bregman, 1990), dinleyicinin bu karışımı çoğu zaman **iki ayrı kaynak** olarak duyacağını öngörür: "hem yağmur hem kızartma". Bu durumda belirsizlik artmaz; sadece "iki şey birden" duyulur, H_cu ise yapay olarak yükselir.

**Öneri:** Ana uyaranlar anlamsal morf (madde 2) olsun. Dalga biçimi karışımı yalnızca bir karşılaştırma koşulu olarak kalabilir (`stimuli/mix_normalize.py mix`). Ön eleme anketine "Bu ses tek bir kaynaktan mı geliyor gibi?" (1–7) sorusu eklenmeli. Doku seslerinde (yağmur, dere, rüzgar) alternatif bir yöntem, McDermott & Simoncelli'nin (2011) doku istatistikleriyle sentezidir.

### 4. Çift içi taşınma (carryover)

40 sesli tasarımda bir katılımcı aynı çiftten birden fazla ses duyar. Bir sesi "yağmur" etiketiyle, aynı çiftin başka bir morfunu "kızartma" etiketiyle duyarsa iki şey olur: etiketin yanlış olabileceğini fark eder ve ilk etiket sonraki sesin algısını belirler. v1'deki rastgele atama ("bir kişi aynı sesi iki farklı isimle duymaz") aynı *çift* için bu sorunu çözmüyor.

**Öneri:** Etiket koşulu **çift düzeyinde** atansın. Her katılımcı, bir çiftin tüm morflarını aynı koşulda duyar (o çift için hep "yağmur", hep "kızartma" ya da hep etiketsiz). Çift–koşul eşleşmesi katılımcılar arasında Latin karesiyle dengelenir, çiftler araya karıştırılarak sunulur. Etiket etkisi yine her ses için katılımcılar arası karşılaştırmayla kestirilir.

### 5. Katılımcı korumaları deney tasarımına gömülü

**Karar (2 Aralık 2026):** Kurumsal etik kurul onayı yok, hakemli dergi yayını hedeflenmiyor. Proje kişisel bir araştırma; sonuçlar açık kaynak olarak paylaşılıyor.

Kurul olmaması korumaları gevşetmez. İnsan katılımcıdan veri toplanıyor ve deneyde bir **aldatma** unsuru var (bazı etiketler kasıtlı olarak yanlış). Aşağıdaki kurallar **ön eleme anketi, etiket değerlik anketi, pilot ve ana deney dahil** her veri toplamada geçerli. Deney uygulaması bunları uygulamadan yayınlanmaz:

1. **Bilgilendirilmiş onam:** Başlamadan önce amaç (aldatmayı bozmayacak düzeyde), süre, ses içeriği, hakları ve anonim verinin açık lisansla paylaşılacağı söylenir. Onay kutusu işaretlenmeden deney başlamaz.
2. **18 yaş sınırı:** Onam ekranında "18 yaşından büyüğüm" onayı zorunlu. Doğum tarihi sorulmaz; onaylamayan katılımcı deneye alınmaz.
3. **Bilgilendirme (debriefing) ve veriyi geri çekme hakkı:** Deney sonunda gerçek amaç ve bazı etiketlerin kasıtlı olarak yanlış olduğu açıklanır. Katılımcı o ekranda "verimi kullanmayın" seçeneğini işaretleyebilir. Ayrıca rastgele bir **katılımcı kodu** gösterilir; daha sonra yapılacak geri çekme talepleri bu kodla karşılanır. Yarıda bırakan katılımcı da bilgilendirme ekranını görür.
4. **Kişisel tanımlayıcı veri yok (KVKK):** Ad, e-posta, IP adresi, konum ve cihaz parmak izi tutulmaz. Barındırma servisi IP kaydetmeyecek biçimde ayarlanır. Paylaşılan veri yalnızca rastgele kodları içerir.
5. **Ses seviyesi ve pürüzlülük üst sınırı:** Tüm sesler -33 LUFS, true peak ≤ -1 dBTP (madde 7). Deney kısık sesle başlama uyarısı ve kalibrasyon sesiyle açılır. Pürüzlülük için önerilen üst sınır 1 asper; kesin değer ön kayıtta yazılır ve sınırı aşan ses ana uyaranlara alınmaz (madde 18).
6. **"Atla / bitir" seçeneği:** Her seste "Atla" düğmesi, her an "Testi bitir" seçeneği ve yarıda bir mola var. Rahatsızlık gerekçesi sorulmaz.

**Sonuçları:** Bu veri sonradan hakemli bir dergiye gönderilemez. Bu yol istenirse etik onaylı yeni bir veri toplaması gerekir. Paylaşımlarda çalışmanın "kurumsal etik onayı olmayan kişisel araştırma" olduğu açıkça yazılır. Preprint sunucuları etik beyanı isteyebilir; preprint isteğe bağlıdır.

### 6. Etiketlerin olumlu/olumsuz olduğu varsayılmamalı

"Kızartma" birçok kişi için iştah açıcı, hoş bir ses; "alkış" ile "dolu" arasındaki fark da kişiden kişiye değişir. Etiketin değerliği (valence) varsayılırsa Δ'nın büyüklüğü etiket seçimine bağlı kalır.

**Öneri:** Ayrı ve kısa bir **etiket norm anketi**: katılımcı ses duymadan yalnızca etiketi okur ve "Bu sesin nasıl olacağını hayal edin: ne kadar hoş?" sorusunu (1–7) yanıtlar. Modelde ikili olumlu/olumsuz yerine bu sürekli **etiket önseli** kullanılır: hoşluk ~ etiket_önseli × belirsizlik. Etiket etkisinin önselle orantılı ölçeklenip ölçeklenmediği de ayrı bir bulgu olur.

---

## B. Önemli — yöntem kalitesi

### 7. Psikoakustik ölçümler kalibrasyon ister
MoSQITo sinyali **Pascal** cinsinden bekler; dijital ±1 değerleri doğrudan verilirse sone, acum ve asper değerleri anlamsız olur. Pürüzlülük ve keskinlik seviyeye doğrusal olmayan biçimde bağlıdır. `features/extract.py` tek bir sabit kalibrasyon kullanıyor: hedef seviyedeki bir klip 65 dB SPL'de çalıyor kabul ediliyor. Bu kabul raporda belirtilmeli. Doğrulama: %100 AM'li, 70 Hz modülasyonlu 1 kHz ton bu kalibrasyonla **1.14 asper** verdi. Tanım gereği 60 dB'de 1 asper olduğundan değer tutarlı.

**Karar (2 Aralık 2026): 40 sesin tamamı için ortak hedef -33 LUFS, true peak ≤ -1 dBTP (4× aşırı örnekleme, ITU-R BS.1770); sınırlayıcı (limiter) kullanılmaz.** Darbeli seslerde tepe ile ortalama seviye arasındaki fark (crest faktörü) 19–32 dB. -23 LUFS'ta yağmur sesleri +4.2 dBFS'ye kadar çıkıp kırpıldı; -30 LUFS'ta bile slerp 0.25 sesi +1.0 dBTP verdi. Sınırı aşan bir ses, tek başına kısılmak yerine tüm seslerin hedefi düşürülerek çözülür; `mix_normalize.py` sınırı aşan dosyayı yazmaz. Kalibrasyon hedefe bağlı olduğundan (-33 LUFS ≈ 65 dB SPL) özellik değerleri değişmez.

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

**Karar (3 Aralık 2026): 1–7.** Ana analiz doğrusal karışık model (`analysis/report.py`). Ses başına Δ analizi ve sıralı bir model, sağlamlık kontrolü olarak ön kayda yazılacak.

### 14. ML tarafında veri sızıntısı ve küçük örneklem
- **Gruplama:** Aynı çiftin morfları aynı kaynak sesleri paylaşır. "Ses bazında dışarıda bırak" çapraz doğrulaması sızıntıya açık; doğrusu **çift bazında dışarıda bırak** (`GroupKFold`, grup = çift).
- **Model C'nin verisi çok küçük:** 40 Δ değeri var. Rastgele orman ve gradyan artırma bu veride ezberler; ridge ile sınırlı kalınmalı. SHAP sonuçları belirsizlik aralıklarıyla verilmeli ve iddialı yorumlardan kaçınılmalı.
- **CLAP İngilizce:** Etiket–ses uyumu için Türkçe etiketlerin İngilizce karşılıkları kullanılmalı; bu durum raporda belirtilmeli.

### 15. H2 ile H3 iç içe geçebilir
Çok keskin ya da pürüzlü sesler (tırnak kazıma) aynı zamanda daha az belirsiz olabilir; bu durumda iki hipotezin etkileri birbirinden ayrılamaz. İkisi aynı modelde birlikte yer almalı: Δ ~ belirsizlik + keskinlik + pürüzlülük. Morf tasarımı burada da yardımcı olur, çünkü çift içinde akustik özellikler yumuşak biçimde değişir.

### 16. Kulaklık testi: Huggins perdesi
Woods ve ark.'nın (2017) karşı faz testi yaygın, ama Milne ve ark. (2021), dikotik perdeye (Huggins) dayalı testin hoparlörle geçilmesinin çok daha zor olduğunu gösterdi. İkisinin birlikte kullanılması en sağlam seçenek.

### 17. Morf yöntemi: ilk test bulguları (yağmur ↔ kızartma, tek tohum)
- **Doğrusal ara değer gömme büyüklüğünü küçültür:** Ortada gömme büyüklüğü uçlardakinin %78'ine iniyor; slerp büyüklüğü %100'de tutuyor.
- **Doğrusal ara değer 0.55–0.65'te "üçüncü bir ses" üretti:** Bu sesler iki uca da ~25 dB uzaktı (uçlar arası uzaklık 18.8 dB) ve pürüzlülükleri 3.5–4.1 asper çıktı (diğer seslerde 0.05–0.3). Dinleyici bunları "ikisine de benzemeyen, bambaşka sesler" olarak tanımladı.
- **Slerp daha düzgün:** Ara düzeylerde ortalama "yol sapması" 1.19 (doğrusalda 1.87), en yüksek pürüzlülük 0.29 asper, spektral merkez tamamen tek yönlü (ρ = +1.00).
- **Kalan sorun, token hizalaması:** İki promptta aynı konumdaki tokenların ortalama kosinüs benzerliği 0.16. Her iki yöntem de alakasız kelimeleri konum konum harmanlıyor. Alternatif olarak gürültü tahminlerini birleştirmek (composable guidance) bu sorunu yapısal olarak ortadan kaldırır.
- "Yol sapması" = (yağmura uzaklık + kızartmaya uzaklık) / uçlar arası uzaklık. Değer, ortalama log-mel spektrumu üzerinden hesaplanıyor; 1.0, iki ucu birleştiren düz çizgi üzerinde olmak demek.

### 18. Ses güvenliği: uyaranlar baş ağrısı yapabilir
İlk testte dinleyici, doğrusal morfun pürüzlü ara sesleri (3.5–4.1 asper) sırasında **baş ağrısı** bildirdi. Yüksek pürüzlülük, rahatsızlığın bilinen en güçlü belirleyicilerinden biri (bkz. 1.1). Bu yüzden:
- Ön eleme ve pilotta her ses için **rahatsızlık / "bu ses sizi rahatsız etti mi?"** sorusu sorulmalı ve bir eşik belirlenmeli.
- **Pürüzlülük üst sınırı** ön kayıtta belirtilmeli (ör. 1 asper). Bu sınırı aşan üretim artefaktları ana uyaranlara alınmamalı.
- Deneyde katılımcıya **atlama ve bırakma** hakkı, yarıda bir mola ve kısık sesle başlama uyarısı verilmeli. `kor_dinle.html` bunları uyguluyor.
- Bu önlemler madde 5'teki zorunlu katılımcı korumaları listesinde (5 ve 6. kurallar) yer alıyor.

---

## C. Pratik notlar

- **Yerel GPU yeterli:** RTX 4060 (8 GB) üzerinde Stable Audio Open fp16 ile tepe bellek 5.47 GiB, ses başına ~36 sn (100 adım). Colab yalnızca yedek seçenek.
- **Model erişimi:** `stabilityai/stable-audio-open-1.0` Hugging Face'te erişimi kısıtlı (gated) bir model. Model sayfasında lisansı kabul etmek ve `hf auth login` ile giriş yapmak gerekiyor. Lisans: Stability AI Community License. Hangi seslerin yapay zekayla üretildiği raporda açıkça belirtilmeli.
- **Ön kayıt:** `power_sim.py` çıktıları ve seçilen parametreler OSF ön kaydına eklenmeli.
- **Kaynakça:** Cox (2008) ve Edelstein (2020) künyeleri v1'de işaretli; orijinallerinden doğrulanacak.

---

## Takvim sıkıştırma kararları (3 Aralık 2026)

Hedef: **15 Ocak 2027.** Önceki hesap 4 Nisan 2027'yi gösteriyordu.

**Mesut'un kararları (3 Aralık 2026):**
- **Senaryo A:** Türkçe etiketler, yalnızca ücretsiz kanallar. Hedef 120, alt sınır 90. Toplama 10 Ocak'ta ya da 120 kişiye ulaşınca durur.
- **Ara kontrol, 29 Aralık:** 40 kişinin altındaysak seçenekler yeniden değerlendirilir (süreyi uzatmak, ücretli platform, alt sınırı korumak).
- **Puan ölçeği 1–7** (madde 13).
- **Çıkarıldı:** kontrol sesleri (ESC-50/FSD50K) ve uyarılma puanı.
- **Etikete inanç sorusu** yalnızca deney sonunda, etiketli her çift için bir kez sorulur (madde 12).
- **CLAP kalıyor:** Etiket–ses uyumu Model B'ye eklenecek.
- **H_cu ana deneyden:** Etiketsiz dinlenen her sesten sonra "Bu ses neydi?" diye sorulur. H_cu buradan hesaplanır (ses başına ~40 yanıt).
- **Değerlik anketi** ses içermeyen ayrı bir bağlantı.
- **Pilot sırası:** Önce etiketsiz tanıma, sonra etiketli prova.
- **Ana oturum 10–12 dakikayı aşmayacak.** Pilot daha uzun olabilir.

### Paralel çalışma
Morf kararı çıktığı gece 40 ses üretilir (8 çift × 5 düzey × ~5 tohum ≈ 200 ses, ~2 saat GPU). Ertesi gün tohum seçimi, seviye ve pürüzlülük kontrolü yapılır. Deney uygulaması aynı günlerde kurulur. Uygulamada şu ekranlar olacak:
- Onam ve "18 yaşından büyüğüm" onayı
- Kulaklık testi
- Etiketli dinleme ve puanlama
- Atla / bitir seçenekleri
- Bilgilendirme (debriefing), "verimi kullanmayın" seçeneği ve geri çekme kodu

Uygulamanın üreteceği dosya biçimi analiz hattıyla sabitlendi (`analysis/fake_data.py` başındaki sütun listesi).

### Ön eleme ve pilot tek turda: H2'yi zayıflatır mı?
Pilot **10 kişi / 3 gün** olacak. Değerlendirme:
- **H2'nin ana testi zayıflamaz.** Belirsizlik morf düzeyiyle manipüle ediliyor; ana test (L × A) H_cu'ya ihtiyaç duymuyor. Güncellenmiş simülasyon (`analysis/power_sim.py`, etiket çift başına, çift sabit etkili) bunu gösteriyor. Orta etkide (γ = 0.25) H2'nin gücü 60 kişiyle 0.84, 90 kişiyle 0.92, 120 kişiyle 0.94. Küçük etkide (γ = 0.15) 120 kişiyle bile 0.56. H3'ün gücü 120 kişiyle ~0.30, yani H3 düşük güçlü ve keşif niteliğinde raporlanmalı.
- **Zayıflayan şey manipülasyon kontrolü.** 10 kişiden hesaplanan H_cu çok gürültülü: bir sese en fazla 10 farklı yanıt düşer ve Miller–Madow düzeltmesi bile büyük sapma bırakır. **Öneri:** H_cu'yu ana deneydeki *etiketsiz* denemelerden toplamak. Her katılımcı 2–3 çifti etiketsiz duyuyor. Bu seslerden sonra "Bu ses neydi?" sorusu eklenirse, 120 kişiyle her ses için ~40 yanıt çıkar. Pilot yalnızca kabaca bir devam/dur kararı verir: α = 0.5 sesleri gerçekten daha belirsiz mi?
- **Sıra kuralı:** Pilotta önce etiketsiz serbest tanıma, sonra etiketli akış provası gelir. Ters sıra, tanıma yanıtlarını etiketlere kaydırır.
- **Değerlik anketi aynı turda olmamalı.** Sesleri dinleyen kişi, "kızartma" etiketini az önce duyduğu yapay ses üzerinden puanlar. Etiketleri sesten önce okutmak da serbest tanımayı etiket listesine yönlendirir. **Öneri:** Değerlik anketi ses içermeyen, 2 dakikalık ayrı bir bağlantı olsun ve deneye katılmayacak kişilere dağıtılsın. Hedef en az 30 kişi.
- Pilot katılımcıları ana deneye alınmaz (madde 11).
- Pilotun eski görevlerinden biri, güç analizi için varyans tahmini yapmaktı. 10 kişi buna yetmez. Bu yüzden N önceden sabitlenir: **hedef 120, alt sınır 90**. Durdurma kuralı ön kayda yazılır: 10 Ocak'ta ya da 120 kişiye ulaşınca toplama durur, hangisi önce gelirse. Veri gelirken "yeterli mi?" diye bakıp durmak (optional stopping) yok.

### Analiz hattı hazır
`python -m analysis.fake_data data/sahte` sahte veri üretir. `python -m analysis.report data/sahte reports/sahte` tek komutla şunları çalıştırır:
- Karışık model (H1–H3, Holm düzeltmesi)
- Ses başına Δ ve %95 GA
- H_cu manipülasyon kontrolü
- Modeller A/B/C (bir çift dışarıda çapraz doğrulama) ve SHAP (çiftler üzerinden bootstrap)
- 6 figür ve `rapor.md`

Gerçek veri geldiğinde ilk argüman `data/gercek` olur. Geri çekilen katılımcılar (`geri_cekme.csv` ya da `veri_kullanilmasin = 1`) otomatik çıkarılır. Sahte veri raporu her başlıkta "SAHTE VERİ" diye işaretlenir ve depoya girmez.

### Kapsam
- **3.4 Ayrımlama ek görevi: isteğe bağlı, bu sürümde yok.**
- Önerilen kesintiler ve kararlar (3 Aralık):
  1. ~~**ESC-50/FSD50K kontrol sesleri (8–10 ses):**~~ **Çıkarıldı.** Morfun α = 0 ve α = 1 uçları zaten "net ses" işlevi görüyor. Bunlar oturumu %20–25 uzatır ve hiçbir hipotez test etmez.
  2. ~~**Uyarılma puanı:**~~ **Çıkarıldı.** Hiçbir hipotezde yok, her denemeyi uzatıyor. Kesilirse oturum ~4 dakika kısalır, bu da tamamlama oranını artırır.
  3. **Her denemede "etikete inanç" sorusu:** **Karar: yalnızca sonda.** Madde 12'deki şüphe birikimi riskine karşı yalnızca deney sonunda, çift başına bir kez sorulsun.
  4. **CLAP etiket–ses uyumu:** **Karar: kalıyor.** ~600 MB model indirmesi ve İngilizce çeviri gerektiriyor. Model B şimdilik morf düzeyinden hesaplanan uyumu kullanıyor. `clap_*` sütunları eklenirse hat bunları otomatik alır.
  5. **H_cu kodlaması (karar bekliyor):** İkinci kodlayıcı olarak açıkça beyan edilmiş bir LLM kullanılabilir. Mesut rastgele 200 yanıtı kodlar ve κ raporlanır.
- **Paylaşım sızıntısı kuralı:** Katılımcılar büyük olasılıkla LinkedIn çevresinden gelecek. Bu yüzden veri toplama kapanana kadar şunlar paylaşılmaz: "yağmur mu kızartma mı" videosu, morf sesleri, etiket manipülasyonu ve Medium yazı 1. Önceki paylaşımlar yalnızca süreçten genel olarak söz eder. GitHub deposu da kapanışa kadar gizli kalır.

---

## Takvim (3 Aralık 2026'da yeniden hesaplandı)

**Ortak kısım (bütün senaryolar):**

| Tarih | İş |
|---|---|
| 3 Ara | Kör dinleme (Mesut) |
| 4 Ara | Morf kararı. Composable guidance denemesi gerekirse +2 gün, tüm takvim kayar |
| 4–5 Ara (gece) | 40 sesin üretimi |
| 6 Ara | Tohum seçimi, seviye ve pürüzlülük kontrolü, özellik çıkarımı |
| 4–10 Ara | Deney uygulaması (paralel), ön kayıt taslağı; değerlik anketi bağlantısı açılır |
| 11–13 Ara | Pilot: 10 kişi / 3 gün |
| 14 Ara | Düzeltmeler + OSF ön kaydı (N = 120, alt sınır 90, durdurma kuralı) |

**Senaryo A: Türkçe, yalnızca ücretsiz kanallar**

| Tarih | İş |
|---|---|
| 15 Ara – 10 Oca | Veri toplama. Yılbaşı tatilinde (24 Ara – 3 Oca) akış düşük |
| 11 Oca | Durdurma: ≥ 90 kişi varsa analize geçilir. Yoksa toplama 24 Ocak'a uzar |
| 11–12 Oca | Analiz (tek komut) ve yorum |
| 13–15 Oca | Yazılar ve final paylaşımı |

Bitiş: 90 kişiye ulaşılırsa **15 Ocak**, ulaşılmazsa ~26 Ocak.

**Senaryo B1: İngilizce etiketler, Prolific**

| Tarih | İş |
|---|---|
| 15 Ara | 10 kişilik yumuşak başlangıç, sorun yoksa 120 kişiye açılır (birkaç saat – 2 gün) |
| 17–18 Ara | Analiz |
| 19 Ara – 15 Oca | Yazılar, tatile rahat sığar |

Bitiş: veri ve analiz **18 Aralık**, yayın 15 Ocak'a kadar.

**Senaryo B2: Türkçe, ticari panel (Türkiye)**
Teklif hemen istenir (3–10 Ara). Toplama 15 Ara – 8 Oca arasında yapılır; panel tatilde yavaşlayabilir. Bitiş ~15 Ocak ama belirsiz. Uzun ve kulaklıklı bir dinleme görevi, panellerin standart kısa anket ürünü değil; kalite ve yarıda bırakma riski yüksek.

---

## Katılımcı toplama planı

### Senaryo A: ücretsiz kanallar
- **LinkedIn'de 3 paylaşım:** 15 Ara (başlangıç), 22 Ara (tatil öncesi hatırlatma), 5 Oca (son çağrı, o ana kadarki sayıyla). Her paylaşımın ilk saatinde yorumlara yanıt verilir.
- **Birebir mesaj:** 15–20 kişiye "katılır ve paylaşır mısın?" diye yazılır. Bu genellikle en verimli kanal.
- **Gruplar:** 3–5 öğrenci ya da topluluk grubu (WhatsApp, Discord, Telegram), X ve Instagram hikâyesi. Reddit r/Turkey için önce kurallar kontrol edilir.
- **Kartopu:** Deney sonunda "paylaş" bağlantısı gösterilir.
- **Kaba hesap (varsayım, doğrulanmadı):** Paylaşım başına 1.500–3.000 gösterim, %2 tıklama ve %60 tamamlama, paylaşım başına ~18–36 kişi eder. Üç paylaşım, birebir mesajlar ve gruplarla birlikte beklenti 80–150 kişi. Belirsizlik büyük, bu yüzden alt sınır 90 tutuldu.

**Duyuru metni (3 Aralık'ta sızıntı kuralına göre gözden geçirildi):**

> 🎧 10–12 dakikanızı bir dinleme deneyine ayırır mısınız?
>
> Günlük seslerin nasıl algılandığı üzerine kişisel bir araştırma yürütüyorum. Kulaklıkla ve sessiz bir ortamda, telefondan ya da bilgisayardan katılabilirsiniz.
>
> • Ad, e-posta gibi hiçbir kişisel bilgi toplanmıyor.
> • 18 yaş ve üzeri herkes katılabilir.
> • İstediğiniz an bırakabilir, rahatsız eden bir sesi atlayabilirsiniz.
>
> Deney kapandığında sonuçları burada paylaşacağım.
>
> 👉 [bağlantı]
>
> Paylaşırsanız çok yardımcı olur: hedef 120 kişi, şu an X kişiyiz.
>
> #araştırma #bilim

**Hatırlatma (22 Ara) ve son çağrı (5 Oca):** Aynı metnin ilk satırı değişir ("Tatilden önce 10 dakikanız var mı?" / "Son 5 gün: …"). O ana kadarki sayı yazılır, başka bir şey eklenmez.

**Gözden geçirmede değişenler ve nedenleri:**
- **"Yapay zekâ ile" çıkarıldı.** Seslerin yapay olduğunu ima ediyor; bunu bilen katılımcı etiketlere şüpheyle bakar ve etiket etkisi zayıflar. Yapay zekâ hikâyesi deney kapandıktan sonra anlatılacak.
- **"GitHub" ve #yapayzeka gibi etiketler çıkarıldı.** Aynı ipucunu veriyorlar.
- **Süre 10–12 dakika** olarak güncellendi.

**Kanalların tamamında geçerli kurallar:**
- **"Etiketin Sesi" adı hiçbir yerde geçmez.** Proje adı hipotezi ele veriyor. Gönderide, görselde, sayfa başlığında ve site adresinde kullanılmaz. Uygulamanın başlığı "Ses Algısı Deneyi".
- **Görselde ses örneği, dalga biçimi, spektrogram ya da etiket kelimeleri olmaz.** Düz bir kulaklık görseli ya da görselsiz gönderi yeterli.
- **Yorumlar izlenir.** Deneyi bitirip ayrıntı yazan olursa ("isimler yanlıştı" gibi), yorum gizlenir ve kişiye kibarca neden gizlendiği yazılır. Bilgilendirme ekranı da katılımcılardan ayrıntıları paylaşmamalarını istiyor.
- **15 Ara – 10 Oca arasında projeyle ilgili başka gönderi olmaz:** yapay zekâ, morf, süreç günlüğü. Genel yapay zekâ gönderileri de bu dönemde ertelenirse daha iyi; profil ziyaretçileri son gönderileri görüyor.
- **Ağızdan ağıza yayılan metin de aynı:** WhatsApp ve Discord gruplarına yalnızca bu metin ve bağlantı gider.

### Senaryo B: ücretli platform
- **Prolific'te Türkiye desteklenmiyor.** Türkçe konuşan katılımcılar yalnızca desteklenen ülkelerde (ör. Almanya, Hollanda, İngiltere) yaşayanlar olabilir. Sayıları kamuya açık değil; ücretsiz araştırmacı hesabındaki filtre gösterir. Ayrıca iki dilli yurt dışı nüfusu, Türkiye'deki dinleyicilerden farklı bir örneklem.
- **Prolific maliyeti (20 dk, 120 kişi):**
  - Ödül saat başı £6 (asgari) ile £9 (önerilen) arasında, kişi başı £2–3.
  - Hizmet bedeli %33,3 (akademik) ya da %42,8 (kurumsal). Kişisel hesaba hangisinin uygulanacağı hesap açılınca görülür.
  - Toplam yaklaşık **£320–515**. Kalite elemesi payı için 132 kişi alınırsa ~£350–565. KDV olabilir.
- **Türkiye'de ticari panel** (Cint, Toluna, Pollfish): Fiyat teklifle belirleniyor. Pollfish'in kısa anketler için taban fiyatı yanıt başına $0,95. Çevrim içi araştırma yanıtı için 2026 piyasa ortalaması €12,54. 20 dakikalık dinleme görevi için kaba aralık 120 × €5–13 ≈ **€600–1.500**. Teklif almadan kesin değil.
- **Prolific'te doğrulanmamış bir risk:** Aldatma içeren ve kurumsal etik onayı olmayan kişisel bir çalışmayı kabul edip etmedikleri, hesap açılırken kontrol edilmeli.

### Etiketleri İngilizceye çevirmek
- **Hız:** En güçlü hızlandırıcı. Prolific'in ana havuzu (ABD ve İngiltere, 90 günde ~185 bin aktif kişi) 120 kişiyi saatler içinde doldurur; tatil fark etmez.
- **Katkı:** "Türkçe etiketlerle ilk veri seti" katkısı kaybolur. Çekirdek katkılar dile bağlı değil: morf ile nedensel H2 testi, belirsiz uyaran üretme yöntemi ve etiket duyarlılığı tahmini. İngilizce etiketler literatürle (Heller & Smith, 2022) karşılaştırmayı kolaylaştırır; CLAP için çeviri notu da gerekmez. Bedeli, Türk okuyucuya "Türk dinleyiciler" hikâyesinin zayıflaması.
- **Dikkat:** Değerlik anketi de İngilizce yapılmalı, çünkü etiketlerin anlamı dile göre değişebilir. Örneğin promptta "bacon" var; "frying bacon" İngilizce konuşan biri için büyük olasılıkla hoş bir ses. İki dili tek çalışmada karıştırmak önerilmez: dil, etiket koşuluyla karışan bir değişken olur.

---

## Deney uygulaması (3 Aralık 2026)

**Konum:** `experiment/`. Statik bir sayfa (HTML/JS, çerçevesiz); sunucu gerektirmez ve her ücretsiz statik barındırmada çalışır.

| Dosya | Görevi |
|---|---|
| `site/index.html`, `app.js`, `stil.css` | Akış ve arayüz. Telefon öncelikli: tek sütun, en az 48 piksellik dokunma hedefleri, koyu tema desteği |
| `site/kulaklik.js` | Huggins kulaklık testi. Sesler tarayıcıda üretilir: 600 Hz çevresinde ±%6'lık bant, tek kulakta faz ters çevrilir |
| `site/ayarlar.js` | Gönderim adresi, geri çekme iletişimi, mola sırası, kulaklık testi eşiği |
| `hazirla.py` | 40 sesi opak kodlarla (`s01`–`s40`) siteye kopyalar. Dosya adı çifti ya da morf düzeyini ele vermez. Eşleme `anahtar.csv`'de; `--dev` geliştirme sesleriyle doldurur |
| `donustur.py` | Gönderimleri (JSON satırları) `analysis/report.py`'nin okuduğu CSV'lere çevirir. Oturum sürelerini ve pilottan kestirilen ana oturum süresini yazdırır |
| `apps_script.gs` | Önerilen ücretsiz veri toplama ucu: Google Tablolar + Apps Script |

**Modlar:**
- **Ana deney:** Varsayılan adres.
- **Pilot:** `?mod=pilot`. Önce 40 sesin etiketsiz tanınması (ne olduğu, tek kaynak mı, rahatsız etti mi), sonra 4 çiftle (20 ses) etiketli prova ve geri bildirim alanı.
- **Değerlik anketi:** `?mod=degerlik`. 16 etiket, ses yok, yaklaşık 2 dakika.

**Ana akış:**
1. Giriş
2. Onam: 18+ onayı ve "daha önce katıldınız mı?" sorusu. Deneye katılmış olan kişi nazikçe çıkarılır.
3. Ses seviyesi: −33 LUFS pembe gürültü, döngüde çalar
4. Kulaklık testi: 6 deneme, geçme eşiği 5. Bir kez tekrar hakkı var; ikinci başarısızlıkta deneme sürer ama kayıt `kalite_gecti = 0` olarak işaretlenir.
5. 40 ses: aynı çiftten iki ses art arda gelmez. 20. sesten sonra mola var. Etiketsiz seslerden sonra "Bu ses neydi?" sorulur. Her ekranda "Atla" ve "Testi bitir" bulunur.
6. Son sorular: etikete inanç (etiketli her çift için bir kez), dikkat kontrolü, yaş aralığı, dinleme cihazı, katılım cihazı, gürültü hassasiyeti, mizofoni
7. Bilgilendirme: gerçek amaç, yanlış etiketler ve yapay sesler açıklanır. "Cevaplarım kullanılabilir / gönderilmesin" seçimi yapılır ve katılımcı kodu gösterilir.
8. Gönderim. "Gönderilmesin" seçilirse hiçbir veri gönderilmez.

**Koşul ataması:** Tarayıcıda rastgele yapılır. Her katılımcıda 3/3/2 (olumlu/olumsuz/etiketsiz) çift. Sunucu olmadığı için katılımcılar arası denge blok düzeyinde değil yaklaşık sağlanır: 120 kişide her çift-koşul için beklenen 40 ± ~5 kişi.

**Test (3 Aralık, yerel sunucu, 375 piksel genişlik):** Ana, pilot ve değerlik modları uçtan uca çalıştırıldı; gönderim POST ile alınıp `donustur.py`'den geçirildi. Testte bulunan ve düzeltilen üç hata:
1. Son sorulardaki inanç ölçekleri ekrana basılmıyordu (iç içe dizi tek seviye düzleştiriliyordu).
2. Otomatik ilerleyen ölçeklerde hızlı çift dokunuş iki yanıt kaydedip bir soruyu atlatıyordu; ölçek artık ilk dokunuşta kilitleniyor.
3. "kuş sesi sesi" gibi dil hataları vardı. Etiket artık sabit bir kalıpta gösteriliyor ("Şimdi dinleyeceğiniz ses: …"). İnanç sorusundaki soru eki ünlü uyumuna göre seçiliyor; 16 etiketin hepsi kontrol edildi.

**Süre bütçesi (tahmin; ölçüm pilotta):**

| Aşama | Tahmini süre |
|---|---|
| Giriş + onam | 60–90 sn |
| Ses seviyesi | 20–40 sn |
| Kulaklık testi (gerekirse tekrar) | 40–90 sn |
| Yönerge | 20–30 sn |
| ~27 etiketli ses × ~8 sn | ~3,6 dk |
| ~13 etiketsiz ses × ~15 sn (yazma dahil) | ~3,3 dk |
| Mola | 10–30 sn |
| Son sorular | 60–80 sn |
| Bilgilendirme | 45–60 sn |
| **Toplam** | **~11–13 dk** |

Tahminin üst ucu sınırı aşıyor. Otomatik testte sesler hızlandırıldığı ve tıklamalar anında olduğu için gerçek süre ölçülemedi. Uygulama her aşamanın süresini kaydediyor; `donustur.py` pilottan ana oturum süresini kestiriyor (prova 8 çiftin 4'ünü kapsadığı için deneme süresi ikiyle çarpılıyor).

**Pilot medyanı 12 dakikayı aşarsa sırayla şunlar uygulanır:**
1. Kulaklık testi 6'dan 4 denemeye iner (~15 sn).
2. Onam metni kısaltılır (~20 sn).
3. Katılım cihazı sorusu otomatik algılamayla değiştirilir (~5 sn).
4. Hâlâ aşıyorsa asıl yük olan "Bu ses neydi?" sorusu yeniden değerlendirilir. Karar Mesut'ta.

**Açık kararlar:**
1. **Veri toplama ucu:** Öneri Google Apps Script + Tablo. Ücretsiz; tabloya IP ya da hesap bilgisi yazılmaz. Kurulumu Mesut'un Google hesabıyla yapılır.
2. **Geri çekme iletişimi:** Katılımcının kodunu göndereceği adres (bir e-posta ya da form). `ayarlar.js` içinde boş; doldurulmadan yayınlanmaz.
3. **Barındırma:** Netlify, Cloudflare Pages ya da Vercel (ücretsiz, statik). Bu servislerin erişim kayıtları IP içerebilir; araştırma verisine IP yazılmaz. Onam metni buna göre düzeltildi: IP "araştırma verisine kaydedilmez" ve barındırmanın geçici sunucu kayıtları ayrıca belirtiliyor. Adres "etiket" kelimesini içermemeli.
4. **Kulaklık testini geçemeyenler:** Şu an devam ediyorlar ve işaretleniyorlar. Alternatif, nazikçe deneyden çıkarmak: daha temiz veri, ama kayıp katılımcı.

---

## Ek kaynaklar

Katılımcı havuzu ve fiyat bilgileri 3 Aralık 2026'da şu sayfalardan alındı: [Prolific ödeme modeli](https://researcher-help.prolific.com/en/articles/445230-prolific-s-payment-model), [Prolific katılımcıları ve desteklenen ülkeler](https://researcher-help.prolific.com/en/articles/445224-who-are-the-participants-on-prolific), [Prolific katılımcı SSS (Türkiye istisnası)](https://www.prolific.com/participants-frequently-asked-questions), [Prolific Tea havuz istatistikleri](https://prolifictea.com/stats), [Pollfish fiyatlandırma](https://pricingsaas.com/companies/pollfish), [IBISWorld çevrim içi araştırma fiyat ortalaması](https://www.ibisworld.com/europe/procurement/online-market-research-services/53965181/).

- Bregman, A. S. (1990). *Auditory Scene Analysis.* MIT Press.
- McDermott, J. H., & Simoncelli, E. P. (2011). Sound texture perception via statistics of the auditory periphery. *Neuron, 71*(5), 926–940.
- Miller, G. A. (1955). Note on the bias of information estimates. *Information Theory in Psychology.*
- Milne, A. E., ve ark. (2021). An online headphone screening test based on dichotic pitch. *Behavior Research Methods, 53*, 1551–1562.
- Westfall, J., Kenny, D. A., & Judd, C. M. (2014). Statistical power and optimal design in experiments in which samples of participants respond to samples of stimuli. *JEP: General, 143*(5), 2020–2045.
- Woods, K. J. P., Siegel, M. H., Traer, J., & McDermott, J. H. (2017). Headphone screening to facilitate web-based auditory experiments. *Attention, Perception, & Psychophysics, 79*, 2064–2072.
