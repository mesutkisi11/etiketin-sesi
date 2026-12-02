# Süreç Günlüğü — Etiketin Sesi

Bu dosya projenin ham hikâyesi: ne yaptık, neden yaptık, ne ters gitti, nasıl çözdük. LinkedIn ve Medium yazılarının malzemesi burada birikiyor. Her çalışma oturumunun sonunda güncellenir.

- ★ işaretli girdiler, yazılarda öne çıkarılabilecek ilginç anlar.
- Saatler Türkiye saati. Sayılar depodaki betiklerden ve CSV dosyalarından geliyor.
- İş bölümü: Kod, analiz ve ölçümleri yapay zekâ (Claude Code) yaptı. Sesleri insan kulağıyla dinleyip değerlendiren ve kararları onaylayan Mesut. Her karar bu ikisinin birlikte çalışmasıyla çıktı.

---

## 2 Aralık 2026

### Başlangıç: bir soru ve bir yol haritası
**Ne:** "Aynı belirsiz sesi farklı isimlerle dinletince insanların hoşluk puanı ne kadar değişir?" sorusuyla yola çıktık. İlk olarak bir literatür taraması ve yol haritası (v1) hazırlandı. Dört hipotez belirlendi: etiket etkisi var mı (H1), belirsiz seslerde daha mı büyük (H2), çok sert seslerde sınırlı mı (H3), yapay zekâ bu etkiyi tahmin edebilir mi (H4).
**Neden:** Etiketin koku ve tat algısını değiştirdiği biliniyor; seste bu etkinin hangi seslerde büyüdüğü ve tahmin edilip edilemeyeceği pek çalışılmamış.

### Tasarım incelemesi: plana kendi yapay zekâmızla itiraz ettik
**Ne:** Claude Code'dan v1 planını eleştirmesini istedik. 18 maddelik bir inceleme çıktı (`docs/tasarim-incelemesi.md`). Hepsi onaylandı ve plan v2'ye güncellendi.
**Öne çıkan kararlar:**
- 24 ses yerine 40 ses: 8 ses çifti × 5 "karışım düzeyi".
- Belirsizlik ölçülmek yerine **üretilecek**. Yapay zekâ ile "yağmur" ile "kızartma" arasında kademeli ara sesler yapılacak (anlamsal morf). Böylece "belirsizlik etiketin etkisini büyütür mü?" sorusu, korelasyondan neden-sonuç testine dönüşüyor.
- İki sesi üst üste bindirmek (dalga biçimi karıştırma) ana yöntem değil: Kulak bunu çoğu zaman "iki ayrı ses" olarak duyar, "arada bir ses" olarak değil.
- Bir katılımcı aynı ses çiftini hep aynı etiketle duyacak. Yoksa etiketlerin yanlış olabileceğini fark eder.
- Etiketlerin olumlu ya da olumsuz olduğu varsayılmayacak. "Kızartma" sesi birçok kişiye iştah açıcı gelir. Bunun için ayrı bir etiket anketi yapılacak.

### ★ Güç analizi: belirleyici olan katılımcı sayısı değil, ses sayısı
**Ne:** 1000 tekrarlı bir simülasyon yazdık (`analysis/power_sim.py`).
**Sonuç:** 24 ses ve 120 katılımcıyla ana hipotezin (H2) orta büyüklükteki bir etkiyi yakalama şansı yalnızca %60. Katılımcıyı 240'a çıkarmak bunu %73'e taşıyor. Ses sayısını 40'a çıkarmak ise, 120 katılımcıyla bile %84 veriyor.
**Neden ilginç:** Sezgi "daha çok katılımcı topla" der. Ama soru ses düzeyinde soruluyorsa, sesler arasındaki açıklanamayan farkı yalnızca daha çok ses azaltır.

### Ölçüm araçlarında iki sürpriz
**Sorun 1:** Psikoakustik kütüphane (MoSQITo) sesi Pascal biriminde bekliyor. Dijital dosyadaki değerler doğrudan verilirse pürüzlülük ve keskinlik anlamsız çıkıyor.
**Çözüm:** Sabit bir kalibrasyon ekledik ve bilinen bir test sesiyle doğruladık. %100 genlik modülasyonlu, 70 Hz'de modüle edilmiş 1 kHz ton tanım gereği ~1 asper olmalı; bizim ölçüm 1.14 asper.
**Sorun 2:** Planda kullanılacağı yazan "dalgalanma gücü" ölçüsü MoSQITo 1.2.1'de yok.
**Çözüm:** Yerine bir vekil indeks yazdık. 4 Hz'de dalgalanan tonda 4.65, sabit tonda ~0 veriyor. Raporda gerçek ölçü değil "indeks" diye geçecek.

### Model kurulumu: büyük dosya, yavaş internet
**Ne:** Stable Audio Open modelinin lisansı kabul edildi ve model indirildi.
**Sorun:** İnternet yavaştı; indirme yaklaşık yarım saat sürdü. Kod da ek bir pakete (`torchsde`) ihtiyaç duydu.
**Sonuç:** Model, evdeki ekran kartında (RTX 4060, 8 GB) yarım hassasiyette çalıştı: tepe bellek 5.47 GiB, ses başına ~36 saniye. Bulut GPU'ya gerek kalmadı.

### İlk commit
**Ne:** 19:14'te proje iskeleti GitHub'a gönderildi: uyaran üretimi, akustik özellikler, belirsizlik hesabı ve güç analizi.

### Sesleri dinlemek bile bir sorundu
**Sorun:** Windows'un varsayılan medya oynatıcısı çalma listesindeki dosyalara "erişim izni yok" dedi.
**Çözüm:** Sesleri sırayla çalan küçük bir tarayıcı sayfası yazdık (`stimuli/test_morf/dinle.html`). Sonraki tüm dinlemeler bu yolla yapıldı.

### ★ İlk morf testi: doğrusal karışım "üçüncü bir ses" üretti
**Ne:** İlk çift: "çatıya yağan yağmur" ↔ "tavada cızırdayan pastırma". Aynı başlangıç gürültüsüyle, iki metin tarifinin arasında 9 düzey ürettik.
**Dinleyicinin izlenimi:** Uçlardaki sesler beklendiği gibiydi. 0.55–0.65 arasındaki sesler için Mesut "İkisine de benzemiyor, hele 4–6 bunlar bambaşka seslere benziyor" dedi. Vızıldayan, tuhaf seslerdi ve dinlerken **başı ağrıdı**.
**Ölçüm ne dedi:** Bu üç sesin pürüzlülüğü 3.5–4.1 asper çıktı; diğer seslerde 0.05–0.3. Spektrum olarak iki uca da ~25 dB uzaktılar. İki uç birbirine ise 18.8 dB uzaktı. Yani ara ses, iki ucun arasında değil, bambaşka bir yerdeydi.
**Neden oldu:** İki tarifin sayısal temsilini düz bir çizgiyle karıştırınca ortadaki temsilin "büyüklüğü" uçlardakinin %78'ine düşüyor. Model alıştığı bölgenin dışına çıkıyor.
**Çözüm:** Küresel ara değer (slerp) ile yeniden ürettik. Bu yöntem büyüklüğü sabit tutuyor. Sonuçlar daha düzgün çıktı: ortalama yol sapması 1.19 (doğrusalda 1.87), en yüksek pürüzlülük 0.29 asper. Parlaklık (spektral merkez) yağmurdan kızartmaya tamamen tek yönde değişti.
**Neden ilginç:** Ölçüm tablosu tek başına "tuhaf" demiyordu; bunu ilk fark eden insan kulağı oldu. Ölçüm, kulağın neyi duyduğunu sonradan açıkladı.

### ★ Kök neden adayı: model kelimeleri sıra sıra karıştırıyor
**Ne:** İki tarifte aynı sıradaki kelime parçalarının benzerliğine baktık. Ortalama kosinüs benzerliği yalnızca 0.16.
**Anlamı:** Hem doğrusal yöntem hem slerp, "heavy" ile "bacon" gibi alakasız kelimeleri sırasına göre harmanlıyor. Slerp bunu yumuşatıyor ama çözmüyor.
**Alternatif:** Metin temsillerini değil, modelin iki tarif için ayrı ayrı yaptığı tahminleri karıştırmak (composable guidance). Bu yaklaşım sorunu yapısal olarak ortadan kaldırıyor ama henüz denenmedi.

### ★ Baş ağrısından çıkan güvenlik kuralları
**Ne:** Baş ağrısı, deney tasarımına yeni bir madde ekletti (inceleme madde 18):
- Pürüzlülük için bir üst sınır olacak (önerilen 1 asper). Bu sınırı aşan ses deneye girmeyecek.
- Ön eleme ve pilotta her ses için "Bu ses sizi rahatsız etti mi?" diye sorulacak ve bir eşik belirlenecek.
- Katılımcı her sesi atlayabilecek, testi istediği an bırakabilecek, yarıda mola verecek. Deney kısık sesle başlama uyarısıyla açılacak.

### ★ Yağmur sesleri tavanı deldi: ses seviyesi kararı
**Sorun:** Tüm sesleri yayın standardı olan -23 LUFS'a getirince yağmur sesleri +4.2 dBFS'ye çıktı, yani kırpıldı (bozuldu). -30 LUFS'ta bile bir ara ses sınırı aştı (+1.0 dBTP). Darbeli seslerde tepe ile ortalama seviye arasındaki fark 19–32 dB.
**Seçenekler:** Tepeleri bir sınırlayıcıyla (limiter) ezmek ya da tüm sesleri biraz daha kısık yapmak.
**Karar:** Sınırlayıcı yok, çünkü sesin karakterini, yani tam da ölçtüğümüz şeyi değiştirir. Tüm sesler -33 LUFS ve tepe ≤ -1 dBTP. Sınırı aşan dosyayı betik hiç yazmıyor.

### Kör dinleme testi hazırlandı
**Ne:** Doğrusal ve slerp yöntemiyle üretilmiş 16 ses rastgele kodlarla yeniden adlandırıldı (`k14`, `k93` vb.). Mesut hangi sesin hangi yöntem ve düzeyden geldiğini bilmeden dinleyecek. Her ses için "yağmur ↔ kızartma" kaydırıcısı, bir doğallık puanı ve bir "atla" düğmesi var. Anahtar dosyası depoya girmiyor.
**Neden:** Kendi ürettiğimiz sesleri, hangisinin hangisi olduğunu bilerek değerlendirirsek beklentimiz kulağımızı yönlendirir. Projenin konusu da tam olarak bu.

### ★ Kapsam değişikliği: tez değil, açık bir araştırma
**Ne:** Proje başta bir bitirme projesi adayıydı. Artık kişisel bir araştırma projesi. Sonuçlar GitHub (açık kaynak), Medium ve LinkedIn'de paylaşılacak. Amaç, yapay zekâyla gerçek bir araştırma yapıp süreci şeffafça göstermek.
**Sonuçları:**
- Kurumsal etik kurul onayı alınmıyor ve hakemli dergi yayını hedeflenmiyor. Bu kararı her paylaşımda açıkça yazacağız.
- Katılımcı korumalarının hiçbiri gevşemedi; hepsi deney uygulamasına gömülü: bilgilendirilmiş onam, deney sonunda gerçek amacın açıklanması ve veriyi geri çekme hakkı, kişisel veri toplamama (KVKK), 18 yaş sınırı, ses seviyesi ve pürüzlülük üst sınırı, "atla / bitir" seçeneği.
- Takvimdeki en belirsiz adım (kurul onayını beklemek) ortadan kalktı. Gerçekçi bitiş tarihi 4 Nisan 2027, tamponla en geç 18 Nisan 2027.
**Neden ilginç:** Kurul olmadan da kuralları kendimize koymak, "şeffaf araştırma" iddiasının bir parçası.

---

## 3 Aralık 2026

### ★ Takvim sıkıştırma kararı: Nisan'dan Ocak ortasına
**Ne:** Bitiş hedefi 4 Nisan 2027'den 15 Ocak 2027'ye çekildi.
**Nasıl:**
- Morf kararı çıktığı gece 40 ses üretilecek; deney uygulaması aynı günlerde kurulacak.
- Ön eleme ve pilot tek bir 10 kişilik, 3 günlük tura indirildi.
- Analiz kodu veri gelmeden, sahte veriyle yazıldı.
- Ayrımlama ek görevi bu sürümden çıkarıldı.
**Neden:** Uzun bir takvim, kişisel bir projede ivme kaybı demek. Sıkıştırırken bir hipotezin testini zayıflatıp zayıflatmadığımızı da tek tek kontrol ettik.
**Bedeli:** Küçük pilot, belirsizlik ölçümünü (H_cu) gürültülü yapıyor. Çözüm önerisi: H_cu'yu ana deneydeki etiketsiz seslerden toplamak. Ayrıca katılımcı sayısı pilotla ayarlanamayacağı için önceden sabitlendi: hedef 120, alt sınır 90. Toplama 10 Ocak'ta ya da 120 kişiye ulaşınca duruyor; "yeterince anlamlı çıktı mı?" diye bakıp erken durmak yok.

### ★ Güç analizi yeniden: tasarımı doğru modelleyince tablo değişti
**Ne:** Simülasyonu gerçek tasarıma göre yeniden yazdık: etiket çift başına atanıyor, belirsizlik morf düzeyinden geliyor ve analiz çift içinde yapılıyor.
**Sonuç:** Orta etkide H2'nin gücü 120 kişiyle 0.94, 90 kişiyle 0.92, 60 kişiyle 0.84. Ama H3'ün ("pürüzlü seslerde etiket etkisi sınırlı") gücü 120 kişiyle bile ~0.30.
**Anlamı:** H3'ü baştan "keşif" olarak raporlayacağız. Sonuç çıkmazsa bunun "etki yok" değil "ölçecek güç yoktu" anlamına geldiğini şimdiden yazmış olduk.

### ★ Sahte veri, gerçek bir hatayı yakaladı
**Ne:** Bilinen parametrelerle 120 kişilik sahte bir veri seti ürettik ve analiz hattını uçtan uca çalıştırdık.
**Sorun 1:** Karışık model yakınsamadı. lbfgs, Powell ve Nelder-Mead yöntemlerini karşılaştırdık. Son ikisi aynı noktaya yakınsadı ve Powell daha hızlıydı (21 sn), bu yüzden ona geçtik.
**Sorun 2, asıl ilginç olan:** Gerçekte "pürüzlülük etiket etkisini azaltır" (η = −0.15) olarak kurduğumuz veride, model ters işaretli bir sonuç verdi (+0.17).
**Neden:** Pürüzlülük sesler arasında değil, büyük ölçüde 8 ses çifti arasında değişiyor. Çiftlerin etiket etkisindeki rastgele farklar, pürüzlülüğün etkisi gibi görünüyordu. Çift başına etiket etkisi modele eklenince sonuç doğru yöne döndü (−0.07) ve ses başına analizle tutarlı hale geldi.
**Neden ilginç:** Bu hata gerçek veride çıksaydı, "pürüzlü seslerde etiket daha etkili" diye yanlış bir bulgu yazabilirdik. Sahte veri, gerçeği bildiğimiz için hatayı görmemizi sağladı.
**Diğer gözlemler:**
- Model, gerçek etiket etkisini makul doğrulukla buldu (gerçek ortalama Δ 0.41, tahmin 0.36–0.40). Ses başına tahminlerle gerçek değerler arasındaki korelasyon r = 0.85.
- Deneyden sonra verisini geri çeken iki katılımcı otomatik olarak çıkarıldı.
- Tahmin modellerinin (A, B, C) skoru sahte veride negatif çıktı. Bu kısmen sahte verinin kendisinden: orada akustik özelliklerin çoğu puanı etkilemiyor. Ama bir uyarı da taşıyor: her seferinde bir çifti tümüyle dışarıda bırakan test, 8 çiftle çok sert. Gerçek veride de "yapay zekâ tahmin edemedi" sonucu çıkabilir.

### ★ Türkçe katılımcı mı, hızlı katılımcı mı?
**Ne:** Ücretli platformları araştırdık.
**Bulgu:** En yaygın akademik platform Prolific, Türkiye'de yaşayan katılımcıları kabul etmiyor. Türkçe konuşan katılımcılar yalnızca yurt dışında yaşayanlar olabilir ve sayıları açık değil. İngilizce etiketlerle Prolific'te 120 kişi birkaç saatte toplanabilir; maliyet yaklaşık £320–515. Türkiye'deki ticari panellerde fiyat teklifle belirleniyor; kaba tahmin €600–1.500.
**İkilem:** Hız mı, "Türk dinleyicilerle ilk veri" katkısı mı? Karar Mesut'ta.

### Paylaşım sızıntısı kuralı
**Ne:** Katılımcıların büyük kısmı LinkedIn çevresinden gelecek. "Bu yağmur mu, kızartma mı?" gibi bir paylaşım deneyin sırrını, yani bazı etiketlerin kasıtlı olarak yanlış olduğunu açık eder.
**Karar:** Veri toplama kapanana kadar ses örnekleri, etiket manipülasyonu ve morf yöntemi paylaşılmayacak. Depo da o zamana kadar gizli kalacak. Şeffaflık, deneyi bozmayacak bir sırayla yapılacak.

### Kararlar: Türkçe, ücretsiz, 1–7
**Ne:** Mesut katılımcı toplamada Senaryo A'yı seçti: Türkçe etiketler, yalnızca ücretsiz kanallar.
- Hedef 120, alt sınır 90. Toplama 10 Ocak'ta ya da 120 kişide duruyor.
- 29 Aralık'ta 40 kişinin altındaysak seçenekler yeniden konuşulacak.
- Puan ölçeği 1–7.
- Kontrol sesleri ve uyarılma puanı çıkarıldı. Etikete inanç sorusu yalnızca sonda soruluyor. CLAP kalıyor.
- Belirsizlik (H_cu) ana deneyin etiketsiz seslerinden toplanacak. Değerlik anketi ayrı bir bağlantı olacak.
**Neden ilginç:** Hız yerine "Türk dinleyicilerle ilk veri" katkısı seçildi. Bedeli, yılbaşı tatilinin tam ortasına denk gelen bir toplama dönemi.

### ★ Deney uygulaması: üç hatayı katılımcıdan önce yakaladık
**Ne:** Telefonda çalışan, çerçevesiz bir deney sitesi kuruldu. Ses seviyesi ayarı, tarayıcıda üretilen bir kulaklık testi, 40 ses, mola, son sorular ve bilgilendirme ekranı var. Pilot ve değerlik anketi aynı uygulamanın içinde.
**Küçük ama önemli tasarım seçimleri:**
- Ses dosyalarının adları opak kodlardan oluşuyor (`s17.wav`); meraklı bir katılımcı dosya adından sesin "ara ses" olduğunu anlayamaz.
- Sesler Web Audio ile değil, `<audio>` öğesiyle çalıyor, çünkü iPhone sessiz moddayken Web Audio'yu susturuyor.
- "Cevaplarım gönderilmesin" diyen katılımcının hiçbir verisi sunucuya gitmiyor.
**Nasıl test ettik:** Sayfa telefon genişliğinde açıldı ve tarayıcı içinde çalışan bir test sürücüsü bütün akışı baştan sona tıkladı. Test hızlı bitsin diye sesler yalnızca test sekmesinde 16 kat hızlı çalındı. Gönderimler yerel bir test sunucusuna gidip analiz biçimine çevrildi.
**Bulunan hatalar:**
1. Son sorulardaki "etikete inanç" ölçekleri ekranda hiç görünmüyordu; veriye boş değer düşüyordu.
2. Otomatik ilerleyen bir puan ekranına hızlıca iki kez dokunan kişi iki yanıt kaydediyor ve bir soruyu atlıyordu. Bunu test sürücüsünün kendi aceleciliği ortaya çıkardı.
3. "Şimdi bir **kuş sesi sesi** dinleyeceksiniz." Etiket artık sabit bir kalıpta gösteriliyor. Sondaki sorularda Türkçe soru eki ünlü uyumuna göre seçiliyor (yağmur *muydu*, kızartma *mıydı*, kuş sesi *miydi*).
**Ölçemediğimiz şey:** Gerçek oturum süresi. Tahmin 11–13 dakika, yani sınırın üst ucunda. Uygulama her aşamanın süresini kaydediyor; pilot gerçek süreyi verecek. Aşarsa neyin kısalacağı önceden sıraya kondu.

### ★ Duyuru metni de deneyin parçası
**Ne:** LinkedIn metni "deneyin sırrını ele veriyor mu?" diye gözden geçirildi.
**Değişenler:**
- "Yapay zekâ ile" ifadesi çıktı. Seslerin yapay olduğunu bilen biri etiketlere daha az inanır.
- Projenin adı "Etiketin Sesi" hiçbir yerde geçmeyecek, çünkü ad hipotezin kendisi.
- Deney sürerken yapay zekâ ya da süreç gönderisi yapılmayacak.
**Neden ilginç:** Şeffaflık iddiasıyla deneyin işleyişi burada çatışıyor. Çözüm sıralamada: önce veri, sonra hikâye.

---

## Açık sorular / sıradaki adım

- **Kör dinleme (Mesut, 4 Aralık).** Sonra morf kararı ve 40 sesin üretimi gelecek.
- **Uygulama için açık kararlar:** veri toplama ucu (öneri: Google Apps Script), geri çekme iletişim adresi, barındırma servisi, kulaklık testini geçemeyenlere ne olacağı.
- **29 Aralık ara kontrolü:** 40 kişinin altındaysak seçenekler yeniden değerlendirilecek.
- **Kodlama:** H_cu serbest yanıtlarının ikinci kodlayıcısı (LLM mi, insan mı) henüz kararlaştırılmadı.
