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

## Takvim (2 Aralık 2026'da yeniden hesaplandı)

Etik kurul adımı çıktığı için uyaran üretimini bekletecek bir şey kalmadı; Faz 1, 25 Ocak'tan önceye çekildi. Faz 0'ın çoğu bitti: tasarım kararları, Hugging Face erişimi, yerel GPU'da üretim, ilk morf testi ve GitHub deposu.

| Aşama | Tarih | Çıktı | Paylaşım |
|---|---|---|---|
| 1a. Morf yöntemi | 3–20 Ara | Kör dinleme, yöntem kararı (gerekirse composable guidance denemesi) | LinkedIn duyurusu |
| 1b. 40 ses | 21 Ara – 10 Oca | 8 çiftin üretimi, tohum seçimi, pürüzlülük ve seviye kontrolü | Medium yazı 1 + kısa video |
| 1c. Anketler ve deney uygulaması | 11–24 Oca | Ön eleme, etiket değerlik anketi; onam, debriefing ve atla/bitir ekranları | — |
| 2. Ön eleme + pilot | 25 Oca – 7 Şub | H_cu, 10 kişilik pilot, OSF ön kaydı | — |
| 3. Veri toplama | 8–28 Şub | En az 120 katılımcı | Katılımcı çağrısı |
| 4. Analiz + model | 1–14 Mar | H1–H4, figürler | Medium yazı 2 |
| 5. Yazma + yayın | 15 Mar – 4 Nis | Rapor, yazı 3, Zenodo DOI | Final paylaşımı |
| Tampon | 5–18 Nis | Katılımcı toplama ya da morf yöntemi gecikirse | — |

**Gerçekçi bitiş: 4 Nisan 2027, en geç 18 Nisan 2027.** Eski plan 18 Nisan'da bitiyordu ve buna kurul süresi (haftalar ya da aylar, belirsiz) ekleniyordu. Artık kritik yol katılımcı toplama. Varsayım: Aralık–Ocak'ta haftada birkaç saat çalışılıyor. Haftada 1–2 saatle kalınırsa Faz 1 25 Ocak'a taşar ve bitiş tampona, yani 18 Nisan'a kayar.

---

## Ek kaynaklar

- Bregman, A. S. (1990). *Auditory Scene Analysis.* MIT Press.
- McDermott, J. H., & Simoncelli, E. P. (2011). Sound texture perception via statistics of the auditory periphery. *Neuron, 71*(5), 926–940.
- Miller, G. A. (1955). Note on the bias of information estimates. *Information Theory in Psychology.*
- Milne, A. E., ve ark. (2021). An online headphone screening test based on dichotic pitch. *Behavior Research Methods, 53*, 1551–1562.
- Westfall, J., Kenny, D. A., & Judd, C. M. (2014). Statistical power and optimal design in experiments in which samples of participants respond to samples of stimuli. *JEP: General, 143*(5), 2020–2045.
- Woods, K. J. P., Siegel, M. H., Traer, J., & McDermott, J. H. (2017). Headphone screening to facilitate web-based auditory experiments. *Attention, Perception, & Psychophysics, 79*, 2064–2072.
