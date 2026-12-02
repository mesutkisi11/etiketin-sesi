// Google Apps Script: her gönderimi bağlı tablonun ilk sayfasına bir satır olarak yazar.
// Kaydedilen yalnızca tarih ve uygulamanın gönderdiği JSON'dur; IP ya da hesap bilgisi yazılmaz.
// Kurulum: Tablo > Uzantılar > Apps Script > bu kodu yapıştır > Dağıt > Web uygulaması
// (Çalıştıran: ben, Erişim: Herkes). Çıkan adresi experiment/site/ayarlar.js içindeki endpoint'e yaz.
// Dışa aktarma: B sütununu kopyalayıp her satır bir JSON olacak şekilde gonderimler.jsonl olarak kaydet.

function doPost(e) {
  const veri = JSON.parse(e.postData.contents);
  const sayfa = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  sayfa.appendRow([new Date().toISOString().slice(0, 10), JSON.stringify(veri), veri.mod]);
  return ContentService.createTextOutput("ok");
}
