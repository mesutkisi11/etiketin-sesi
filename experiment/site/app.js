import { AYAR } from "./ayarlar.js";
import { hugginsDenemesi } from "./kulaklik.js";

const MOD = ["pilot", "degerlik"].includes(new URLSearchParams(location.search).get("mod"))
  ? new URLSearchParams(location.search).get("mod")
  : "ana";
const KOSULLAR = ["olumlu", "olumsuz", "yok"];
const app = document.getElementById("app");
const oynatici = new Audio();
oynatici.preload = "auto";

const durum = {
  mod: MOD,
  surum: AYAR.surum,
  katilimci: yeniKod(),
  tarih: new Date().toISOString().slice(0, 10),
  sureler: {},
  bitirme: "tamam",
};
let uyaranlar = null;
const sesUrl = {};
let asamaBasi = performance.now();
const basla = asamaBasi;

function yeniKod() {
  const harfler = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";
  return Array.from(crypto.getRandomValues(new Uint32Array(6)), (v) => harfler[v % harfler.length]).join("");
}

function karistir(dizi) {
  const a = [...dizi];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

function asama(ad) {
  const simdi = performance.now();
  durum.sureler[ad] = Math.round((simdi - asamaBasi) / 1000);
  asamaBasi = simdi;
}

function h(etiket, ozellik = {}, ...cocuklar) {
  const el = document.createElement(etiket);
  for (const [k, v] of Object.entries(ozellik)) {
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "html") el.innerHTML = v;
    else if (v === true) el.setAttribute(k, "");
    else if (v !== false && v != null) el.setAttribute(k, v);
  }
  el.append(...cocuklar.flat(Infinity).filter((c) => c != null && c !== false));
  return el;
}

function ekran(...cocuklar) {
  oynatici.pause();
  oynatici.loop = false;
  app.replaceChildren(h("main", { class: "kart" }, ...cocuklar));
  window.scrollTo(0, 0);
}

function dugme(metin, tikla, sinif = "") {
  return h("button", { class: sinif, onclick: tikla }, metin);
}

function cal(url) {
  return new Promise((coz, reddet) => {
    oynatici.onended = () => coz();
    oynatici.onerror = () => reddet(oynatici.error);
    oynatici.src = url;
    oynatici.play().catch(reddet);
  });
}

function olcek(sol, sag, sec, kilitle = false) {
  const satir = h("div", { class: "olcek" });
  for (let i = 1; i <= 7; i++) {
    satir.append(
      dugme(String(i), (e) => {
        satir.querySelectorAll("button").forEach((b) => {
          b.classList.remove("secili");
          b.disabled = kilitle;
        });
        e.currentTarget.classList.add("secili");
        sec(i);
      }),
    );
  }
  return h("div", {}, satir, h("div", { class: "uclar" }, h("span", {}, sol), h("span", {}, sag)));
}

function secenekler(ad, liste, sec) {
  return h(
    "div",
    { class: "secenekler" },
    liste.map(([deger, metin]) =>
      h("label", {}, h("input", { type: "radio", name: ad, value: deger, onchange: () => sec(deger) }), metin),
    ),
  );
}

function bitirBagi(devam) {
  return h(
    "p",
    { class: "bitir" },
    dugme("Testi bitir", () =>
      ekran(
        h("h2", {}, "Testi bitirmek istiyor musunuz?"),
        h("p", {}, "Bitirirseniz kısa bir bilgilendirme ekranına geçeceksiniz."),
        h("div", { class: "satir" }, dugme("Devam et", devam), dugme("Bitir", erkenBitir, "ikincil")),
      ),
    ),
  );
}

function erkenBitir() {
  durum.bitirme = "erken";
  asama("erken_bitis");
  if (MOD === "degerlik") return gonder();
  bilgilendirme();
}

async function yukle() {
  uyaranlar = await (await fetch("uyaranlar.json")).json();
  const dosyalar = [uyaranlar.kalibrasyon, ...uyaranlar.sesler.map((s) => s.dosya)];
  if (MOD === "degerlik") return;
  for (const d of dosyalar) {
    sesUrl[d] = URL.createObjectURL(await (await fetch(d)).blob());
    const yuzde = Math.round((Object.keys(sesUrl).length / dosyalar.length) * 100);
    document.querySelectorAll(".yukleme").forEach((el) => (el.textContent = `Sesler yükleniyor: %${yuzde}`));
  }
  document.querySelectorAll(".yukleme").forEach((el) => (el.textContent = ""));
}
const yuklendi = yukle();

function giris() {
  if (MOD === "degerlik") return degerlikGiris();
  const sure = MOD === "pilot" ? "Yaklaşık 20 dakika sürer." : "Yaklaşık 10–12 dakika sürer.";
  ekran(
    h("h1", {}, MOD === "pilot" ? "Ses Algısı Deneyi (deneme sürümü)" : "Ses Algısı Deneyi"),
    h("p", {}, "Bu çalışmada kısa günlük sesler dinleyecek ve her birinin size nasıl geldiğini puanlayacaksınız."),
    h(
      "ul",
      {},
      h("li", {}, sure),
      h("li", {}, "Kulaklık gerekir (kablolu ya da kablosuz)."),
      h("li", {}, "Sessiz bir ortamda olun."),
      h("li", {}, "Telefondan ya da bilgisayardan katılabilirsiniz."),
    ),
    dugme("Başla", onam),
  );
}

function onam() {
  const yanit = { yas: false, kabul: false, daha_once: null };
  const devam = dugme("Devam", () => {
    durum.daha_once = yanit.daha_once;
    asama("onam");
    if (yanit.daha_once === "deney") return tekrarKatilim();
    seviye();
  });
  const guncelle = () => (devam.disabled = !(yanit.yas && yanit.kabul && yanit.daha_once));
  const kutu = (alan, metin) =>
    h(
      "label",
      { class: "onay" },
      h("input", { type: "checkbox", onchange: (e) => ((yanit[alan] = e.target.checked), guncelle()) }),
      metin,
    );
  ekran(
    h("h2", {}, "Bilgilendirilmiş onam"),
    h(
      "p",
      {},
      h("b", {}, "Amaç: "),
      "Günlük seslerin nasıl algılandığını ve değerlendirildiğini incelemek. Çalışmanın bazı ayrıntıları, cevaplarınızı etkilememesi için deneyin sonunda açıklanacak.",
    ),
    h(
      "p",
      {},
      h("b", {}, "Ne yapacaksınız: "),
      "Önce ses seviyenizi ayarlayıp kısa bir kulaklık testi yapacaksınız. Sonra 40 kısa ses (her biri 4 saniye) dinleyip puanlayacaksınız.",
    ),
    h(
      "p",
      {},
      h("b", {}, "Sesler: "),
      "Bazı sesler cızırtılı ya da gıcırtılı olabilir ve rahatsız edici gelebilir. Rahatsız olduğunuz bir sesi “Atla” ile geçebilir, istediğiniz an “Testi bitir” ile çıkabilirsiniz. Belirli seslere çok güçlü tepki veriyorsanız (mizofoni) katılmamanızı öneririz.",
    ),
    h(
      "p",
      {},
      h("b", {}, "Veri: "),
      "Adınız, e-postanız, IP adresiniz ya da konumunuz araştırma verisine kaydedilmez (sitenin barındırma hizmeti teknik nedenlerle geçici sunucu kayıtları tutabilir). Size rastgele bir katılımcı kodu verilir. Cevaplarınız yalnızca bu kodla, anonim olarak saklanır ve araştırma bittiğinde açık lisansla (CC BY 4.0) paylaşılabilir.",
    ),
    h(
      "p",
      {},
      h("b", {}, "Haklarınız: "),
      "Katılım gönüllüdür. Deney sonunda verilerinizin kullanılmasını reddedebilir ya da daha sonra katılımcı kodunuzla geri çekebilirsiniz.",
    ),
    h(
      "p",
      { class: "kucuk" },
      "Bu, kişisel bir araştırma projesidir. Bir üniversite etik kurulu onayı yoktur ve hakemli dergide yayımlanması hedeflenmemektedir.",
    ),
    h("p", {}, h("b", {}, "Daha önce bu çalışmaya katıldınız mı?")),
    secenekler(
      "daha_once",
      [
        ["hayir", "Hayır"],
        ["deney", "Evet, bu dinleme deneyine (ya da deneme sürümüne)"],
        ["anket", "Evet, yalnızca kısa kelime anketine"],
      ],
      (v) => ((yanit.daha_once = v), guncelle()),
    ),
    kutu("yas", "18 yaşından büyüğüm."),
    kutu("kabul", "Yukarıdakileri okudum ve katılmayı kabul ediyorum."),
    devam,
  );
  guncelle();
}

function tekrarKatilim() {
  ekran(
    h("h2", {}, "Teşekkürler!"),
    h("p", {}, "Aynı kişinin bu deneye ikinci kez katılmaması gerekiyor. İlginiz için çok teşekkür ederiz."),
  );
}

async function seviye() {
  ekran(h("h2", {}, "Hazırlanıyor"), h("p", { class: "yukleme" }, "Sesler yükleniyor…"));
  await yuklendi;
  let calindi = false;
  const devam = dugme("Ayarladım, devam", () => {
    asama("ses_seviyesi");
    kulaklikTesti(1);
  });
  devam.disabled = true;
  const calDugmesi = dugme("▶ Sesi çal", () => {
    if (!oynatici.paused) {
      oynatici.pause();
      calDugmesi.textContent = "▶ Sesi çal";
      return;
    }
    oynatici.src = sesUrl[uyaranlar.kalibrasyon];
    oynatici.loop = true;
    oynatici.play().catch(() => (calDugmesi.textContent = "▶ Sesi çal"));
    calDugmesi.textContent = "■ Durdur";
    calindi = true;
    devam.disabled = !calindi;
  });
  ekran(
    h("h2", {}, "Ses seviyesi"),
    h("p", {}, "Kulaklığınızı takın. Cihazınızın sesini önce kısın, sonra “Sesi çal” düğmesine basın."),
    h(
      "p",
      {},
      "Sesi rahatça duyabileceğiniz ama rahatsız etmeyecek bir seviyeye getirin. Deney boyunca ses seviyesini değiştirmeyin.",
    ),
    calDugmesi,
    devam,
    bitirBagi(seviye),
  );
}

function kulaklikTesti(deneme) {
  const hedefler = Array.from({ length: AYAR.kulaklikDeneme }, () => Math.floor(Math.random() * 3));
  let dogru = 0;
  const tur = (i) => {
    if (i === hedefler.length) return kulaklikSonuc(deneme, dogru);
    const url = hugginsDenemesi(hedefler[i]);
    const cevaplar = h(
      "div",
      { class: "satir gizli" },
      [0, 1, 2].map((k) =>
        dugme(`${k + 1}. gürültü`, () => {
          URL.revokeObjectURL(url);
          dogru += k === hedefler[i];
          tur(i + 1);
        }),
      ),
    );
    const dinle = dugme("▶ Dinle", async () => {
      dinle.disabled = true;
      await cal(url);
      cevaplar.classList.remove("gizli");
    });
    ekran(
      h("h2", {}, `Kulaklık testi (${i + 1} / ${hedefler.length})`),
      h(
        "p",
        {},
        "Üç gürültü duyacaksınız. Birinin içinde hafif bir ton (ıslık gibi) saklı. Tonu hangi gürültüde duyduysanız onu seçin.",
      ),
      dinle,
      cevaplar,
      bitirBagi(() => tur(i)),
    );
  };
  tur(0);
}

function kulaklikSonuc(deneme, dogru) {
  const gecti = dogru >= AYAR.kulaklikGecme;
  durum.kulaklik = { puan: dogru, deneme, gecti };
  if (!gecti && deneme === 1) {
    return ekran(
      h("h2", {}, "Bir kez daha deneyelim"),
      h(
        "p",
        {},
        "Kulaklığınızın takılı olduğundan ve iki tarafın da çaldığından emin olun. Bu test yalnızca kulaklıkla geçilebiliyor.",
      ),
      dugme("Tekrar dene", () => kulaklikTesti(2)),
    );
  }
  asama("kulaklik");
  if (MOD === "pilot") return pilotTanima();
  yonerge();
}

function denemeListesi(ciftler) {
  const sira = karistir([...Array(ciftler.length).keys()]);
  const kaydir = Math.floor(Math.random() * 3);
  durum.kosullar = Object.fromEntries(ciftler.map((c, i) => [c.kod, KOSULLAR[(sira[i] + kaydir) % 3]]));
  const kodlar = new Set(ciftler.map((c) => c.kod));
  const sesler = uyaranlar.sesler.filter((s) => kodlar.has(s.cift));
  for (let t = 0; t < 1000; t++) {
    const liste = karistir(sesler);
    if (liste.every((s, i) => i === 0 || s.cift !== liste[i - 1].cift)) return liste;
  }
  return karistir(sesler);
}

function yonerge() {
  const ciftler =
    MOD === "pilot" ? karistir(uyaranlar.ciftler).slice(0, AYAR.pilotProvaCift) : uyaranlar.ciftler;
  const liste = denemeListesi(ciftler);
  durum.denemeler = [];
  ekran(
    h("h2", {}, "Deney"),
    h(
      "p",
      {},
      `Şimdi ${liste.length} kısa ses dinleyeceksiniz. Bazı seslerden önce sesin ne olduğu yazacak, bazılarında yazmayacak.`,
    ),
    h(
      "p",
      {},
      "Her sesten sonra, sesin size ne kadar hoş geldiğini 1 (çok rahatsız edici) ile 7 (çok huzur verici) arasında puanlayın. Doğru ya da yanlış cevap yok; ilk izleniminiz önemli.",
    ),
    h("p", {}, "Ne olduğu yazılmayan seslerden sonra, sesin ne olduğunu düşündüğünüzü kısaca yazmanız istenecek."),
    liste.length > AYAR.molaSirasi ? h("p", {}, "Yarıda kısa bir mola olacak.") : null,
    dugme("Başla", () => deneme(liste, 0)),
  );
}

function soruEki(kelime) {
  const unlu = [...kelime.toLocaleLowerCase("tr")].reverse().find((c) => "aıoueiöü".includes(c));
  return { a: "mıydı", ı: "mıydı", o: "muydu", u: "muydu", e: "miydi", i: "miydi", ö: "müydü", ü: "müydü" }[unlu];
}

function etiketMetni(cift, kosul) {
  const c = uyaranlar.ciftler.find((x) => x.kod === cift);
  return kosul === "olumlu" ? c.olumlu : kosul === "olumsuz" ? c.olumsuz : "";
}

function deneme(liste, i) {
  if (i === liste.length) {
    asama("denemeler");
    return sonSorular();
  }
  if (i === AYAR.molaSirasi && !durum.molaVerildi) {
    durum.molaVerildi = true;
    return ekran(
      h("h2", {}, "Yarıladınız!"),
      h("p", {}, "İsterseniz kısa bir mola verin. Hazır olduğunuzda devam edin; ses seviyesini değiştirmeyin."),
      dugme("Devam", () => deneme(liste, i)),
    );
  }
  const s = liste[i];
  const kosul = durum.kosullar[s.cift];
  const etiket = etiketMetni(s.cift, kosul);
  const kayit = {
    sira: i + 1,
    kod: s.kod,
    cift: s.cift,
    kosul,
    etiket,
    hosluk: null,
    atlandi: 0,
    tanim: "",
    dinleme_sayisi: 0,
    sure_ms: 0,
  };
  const t0 = performance.now();
  const bitir = () => {
    kayit.sure_ms = Math.round(performance.now() - t0);
    durum.denemeler.push(kayit);
    deneme(liste, i + 1);
  };
  const tanimAlani = h("input", { type: "text", maxlength: 60, placeholder: "Örn. bir şey kırılıyor" });
  const tanimDevam = dugme("Devam", () => {
    kayit.tanim = tanimAlani.value.trim();
    bitir();
  });
  tanimDevam.disabled = true;
  tanimAlani.addEventListener("input", () => (tanimDevam.disabled = !tanimAlani.value.trim()));
  const tanim = h(
    "div",
    { class: "gizli" },
    h("p", {}, h("b", {}, "Bu ses neydi? "), "Aklınıza gelen ilk şeyi kısaca yazın."),
    tanimAlani,
    h(
      "div",
      { class: "satir" },
      tanimDevam,
      dugme(
        "Bilmiyorum",
        () => {
          kayit.tanim = "bilmiyorum";
          bitir();
        },
        "ikincil",
      ),
    ),
  );
  const puan = h(
    "div",
    { class: "gizli" },
    h("p", {}, h("b", {}, "Bu ses size ne kadar hoş geldi?")),
    olcek("Çok rahatsız edici", "Çok huzur verici", (p) => {
      kayit.hosluk = p;
      if (kosul !== "yok") return setTimeout(bitir, 250);
      puan.classList.add("gizli");
      tanim.classList.remove("gizli");
      tanimAlani.focus();
    }, true),
  );
  const dinle = dugme("▶ Dinle", async () => {
    dinle.disabled = true;
    kayit.dinleme_sayisi += 1;
    await cal(sesUrl[s.dosya]);
    dinle.textContent = "↻ Tekrar dinle";
    dinle.className = "ikincil";
    dinle.disabled = kayit.dinleme_sayisi >= 2;
    if (!kayit.hosluk) puan.classList.remove("gizli");
  });
  ekran(
    h("div", { class: "ilerleme" }, h("div", { style: `width:${(i / liste.length) * 100}%` })),
    h("p", { class: "kucuk" }, `${i + 1} / ${liste.length}`),
    h(
      "p",
      { class: "etiket" },
      etiket ? ["Şimdi dinleyeceğiniz ses: ", h("b", {}, etiket)] : "Şimdi bir ses dinleyeceksiniz.",
    ),
    dinle,
    puan,
    tanim,
    h(
      "p",
      { class: "satir alt" },
      dugme(
        "Atla",
        () => {
          kayit.atlandi = 1;
          kayit.hosluk = null;
          bitir();
        },
        "ikincil",
      ),
    ),
    bitirBagi(() => deneme(liste, i)),
  );
}

function pilotTanima() {
  const liste = karistir(uyaranlar.sesler);
  durum.tanima = [];
  const tur = (i) => {
    if (i === liste.length) {
      asama("pilot_tanima");
      return ekran(
        h("h2", {}, "Birinci bölüm bitti"),
        h("p", {}, "Şimdi deneyin kendisini kısaltılmış haliyle deneyeceksiniz."),
        dugme("Devam", yonerge),
      );
    }
    const s = liste[i];
    const kayit = { sira: i + 1, kod: s.kod, tanim: "", tek_kaynak: null, rahatsiz: null, dinleme_sayisi: 0 };
    const t0 = performance.now();
    const alan = h("input", { type: "text", maxlength: 60 });
    const devam = dugme("Devam", () => {
      kayit.tanim = alan.value.trim() || "bilmiyorum";
      kayit.sure_ms = Math.round(performance.now() - t0);
      durum.tanima.push(kayit);
      tur(i + 1);
    });
    const guncelle = () => (devam.disabled = !(kayit.tek_kaynak && kayit.rahatsiz));
    const sorular = h(
      "div",
      { class: "gizli" },
      h("p", {}, h("b", {}, "Bu ses neydi? "), "Bilmiyorsanız boş bırakın."),
      alan,
      h("p", {}, h("b", {}, "Bu ses tek bir kaynaktan mı geliyor gibi?")),
      olcek("Kesinlikle birden fazla", "Kesinlikle tek", (p) => ((kayit.tek_kaynak = p), guncelle())),
      h("p", {}, h("b", {}, "Bu ses sizi rahatsız etti mi?")),
      secenekler(
        `rahatsiz${i}`,
        [
          ["hayir", "Hayır"],
          ["biraz", "Biraz"],
          ["evet", "Evet"],
        ],
        (v) => ((kayit.rahatsiz = v), guncelle()),
      ),
      devam,
    );
    guncelle();
    const dinle = dugme("▶ Dinle", async () => {
      dinle.disabled = true;
      kayit.dinleme_sayisi += 1;
      await cal(sesUrl[s.dosya]);
      dinle.disabled = kayit.dinleme_sayisi >= 2;
      dinle.textContent = "↻ Tekrar dinle";
      sorular.classList.remove("gizli");
    });
    ekran(
      h("p", { class: "kucuk" }, `Birinci bölüm: ${i + 1} / ${liste.length}`),
      h("p", { class: "etiket" }, "Şimdi bir ses dinleyeceksiniz."),
      dinle,
      sorular,
      bitirBagi(() => tur(i)),
    );
  };
  ekran(
    h("h2", {}, "Birinci bölüm"),
    h(
      "p",
      {},
      `${liste.length} kısa ses dinleyeceksiniz. Her sesten sonra sesin ne olduğunu düşündüğünüzü yazın ve iki kısa soruyu cevaplayın.`,
    ),
    dugme("Başla", () => tur(0)),
  );
}

function sonSorular() {
  const etiketli = Object.entries(durum.kosullar).filter(
    ([c, k]) => k !== "yok" && durum.denemeler.some((d) => d.cift === c),
  );
  const cevap = { inanc: {}, demografi: {} };
  const devam = dugme("Devam", () => {
    durum.inanc = etiketli.map(([c, k]) => ({ cift: c, etiket: etiketMetni(c, k), puan: cevap.inanc[c] ?? null }));
    durum.dikkat_gecti = cevap.dikkat === 2;
    durum.demografi = cevap.demografi;
    if (MOD === "pilot") durum.geri_bildirim = geriBildirim.value.trim();
    asama("son_sorular");
    bilgilendirme();
  });
  const geriBildirim = h("textarea", { rows: 3, maxlength: 1000 });
  const demo = (alan, soru, liste) => [
    h("p", {}, h("b", {}, soru)),
    secenekler(alan, liste, (v) => (cevap.demografi[alan] = v)),
  ];
  ekran(
    h("h2", {}, "Son birkaç soru"),
    etiketli.map(([c, k]) => {
      const e = etiketMetni(c, k);
      return [
        h("p", {}, h("b", {}, `Size “${e}” olarak tanıtılan sesler gerçekten ${e} ${soruEki(e)}?`)),
        olcek("Kesinlikle hayır", "Kesinlikle evet", (p) => (cevap.inanc[c] = p)),
      ];
    }),
    h("p", {}, h("b", {}, "Dikkat kontrolü: Lütfen bu satırda 2'yi seçin.")),
    olcek("", "", (p) => (cevap.dikkat = p)),
    demo("yas", "Yaşınız", [
      ["18-24", "18–24"],
      ["25-34", "25–34"],
      ["35-44", "35–44"],
      ["45-54", "45–54"],
      ["55+", "55 ve üzeri"],
      ["belirtmek_istemiyorum", "Belirtmek istemiyorum"],
    ]),
    demo("cihaz", "Neyle dinlediniz?", [
      ["kulak_ici", "Kulak içi kulaklık"],
      ["kulak_ustu", "Kulak üstü kulaklık"],
      ["hoparlor", "Hoparlör"],
    ]),
    demo("platform", "Hangi cihazdan katıldınız?", [
      ["telefon", "Telefon"],
      ["bilgisayar", "Bilgisayar"],
      ["tablet", "Tablet"],
    ]),
    h("p", {}, h("b", {}, "Genel olarak gürültüye ne kadar hassassınız?")),
    olcek("Hiç hassas değilim", "Çok hassasım", (p) => (cevap.demografi.gurultu_hassasiyeti = p)),
    demo(
      "mizofoni",
      "Bazı sesler (çiğneme, nefes, kalem tıkırtısı gibi) sizde yoğun öfke ya da tiksinti uyandırır mı?",
      [
        ["evet", "Evet"],
        ["hayir", "Hayır"],
        ["emin_degilim", "Emin değilim"],
      ],
    ),
    MOD === "pilot"
      ? [h("p", {}, h("b", {}, "Anlaşılmayan ya da sorun çıkan bir şey oldu mu? (isteğe bağlı)")), geriBildirim]
      : null,
    devam,
  );
}

function bilgilendirme() {
  let izin = null;
  const gonderDugmesi = dugme("Gönder ve bitir", () => (izin ? gonder() : tesekkur(false)));
  gonderDugmesi.disabled = true;
  const iletisim = AYAR.iletisim || "[iletişim adresi eklenecek]";
  ekran(
    h("h2", {}, "Teşekkürler! Şimdi çalışmanın gerçek amacı"),
    h("p", {}, "Bu deney, bir sesin adının, o sesi ne kadar hoş bulduğumuzu değiştirip değiştirmediğini ölçüyor."),
    h(
      "p",
      {},
      "Bu yüzden bazı seslerden önce gösterilen isimler kasıtlı olarak yanlıştı: aynı ses bazı katılımcılara bir isimle, bazılarına başka bir isimle tanıtıldı, bazıları ise sesi isimsiz duydu.",
    ),
    h(
      "p",
      {},
      "Seslerin hepsi yapay zekâyla (Stable Audio Open) üretildi. Çoğu iki farklı ses arasında kademeli geçiş yapacak şekilde tasarlandı; bu yüzden bazıları belirsiz ya da tuhaf gelmiş olabilir.",
    ),
    h(
      "p",
      {},
      "Bunu baştan söyleseydik isimlerin etkisini ölçemezdik. Sizi yanılttığımız için anlayışınızı rica ediyoruz.",
    ),
    h("p", {}, h("b", {}, "Bu bilgiyle birlikte cevaplarınızın kullanılmasına izin veriyor musunuz?")),
    secenekler(
      "izin",
      [
        ["evet", "Evet, cevaplarım bu araştırmada kullanılabilir."],
        ["hayir", "Hayır, cevaplarım gönderilmesin."],
      ],
      (v) => {
        izin = v === "evet";
        gonderDugmesi.disabled = false;
        gonderDugmesi.textContent = izin ? "Gönder ve bitir" : "Bitir";
      },
    ),
    h(
      "div",
      { class: "kutu" },
      h("p", {}, "Katılımcı kodunuz: ", h("b", { class: "kod" }, durum.katilimci)),
      h(
        "p",
        { class: "kucuk" },
        `Cevaplarınızı daha sonra geri çekmek isterseniz bu kodu ${iletisim} adresine göndermeniz yeterli. Kodu not alın; başka hiçbir bilgi gerekmez.`,
      ),
    ),
    h(
      "p",
      { class: "kucuk" },
      "Lütfen deneyin ayrıntılarını (yanlış isimler, yapay sesler) kimseyle paylaşmayın; bu, sonraki katılımcıların cevaplarını etkiler. Bağlantıyı paylaşabilirsiniz.",
    ),
    gonderDugmesi,
  );
}

function veri() {
  durum.sureler.toplam = Math.round((performance.now() - basla) / 1000);
  const { molaVerildi, ...kalan } = durum;
  return kalan;
}

async function gonder() {
  const paket = veri();
  if (!AYAR.endpoint) {
    const a = h("a", {
      href: URL.createObjectURL(new Blob([JSON.stringify(paket, null, 1)], { type: "application/json" })),
      download: `${paket.mod}_${paket.katilimci}.json`,
    });
    a.click();
    console.log(paket);
    return tesekkur(true);
  }
  ekran(h("h2", {}, "Gönderiliyor…"));
  try {
    const yanit = await fetch(AYAR.endpoint, {
      method: "POST",
      headers: { "Content-Type": "text/plain;charset=utf-8" },
      body: JSON.stringify(paket),
    });
    if (!yanit.ok) throw new Error(yanit.status);
    tesekkur(true);
  } catch {
    ekran(
      h("h2", {}, "Gönderilemedi"),
      h("p", {}, "Bağlantıda bir sorun oldu. İnternetinizi kontrol edip tekrar deneyin."),
      dugme("Tekrar dene", gonder),
    );
  }
}

function tesekkur(gonderildi) {
  const paylas = navigator.share
    ? dugme("Bağlantıyı paylaş", () => navigator.share({ url: location.origin + location.pathname }), "ikincil")
    : null;
  ekran(
    h("h2", {}, "Çok teşekkürler!"),
    h("p", {}, gonderildi ? "Cevaplarınız kaydedildi." : "Cevaplarınız gönderilmedi."),
    MOD === "degerlik" ? null : paylas,
  );
}

function degerlikGiris() {
  const yanit = { yas: false, kabul: false, katildi: null };
  const devam = dugme("Başla", () => {
    durum.dinleme_deneyine_katildi = yanit.katildi;
    asama("onam");
    degerlikSorulari();
  });
  const guncelle = () => (devam.disabled = !(yanit.yas && yanit.kabul && yanit.katildi));
  const kutu = (alan, metin) =>
    h(
      "label",
      { class: "onay" },
      h("input", { type: "checkbox", onchange: (e) => ((yanit[alan] = e.target.checked), guncelle()) }),
      metin,
    );
  ekran(
    h("h1", {}, "Kısa Kelime Anketi"),
    h(
      "p",
      {},
      "Bazı günlük seslerin adlarını göreceksiniz. Her biri için o sesi duyduğunuzu hayal edip size ne kadar hoş geleceğini puanlayacaksınız. Yaklaşık 2 dakika sürer; ses dinlemeniz gerekmez.",
    ),
    h(
      "p",
      { class: "kucuk" },
      "Ad, e-posta, IP adresi ya da konum araştırma verisine kaydedilmez; cevaplar rastgele bir kodla anonim olarak saklanır ve açık lisansla paylaşılabilir. Katılım gönüllüdür, istediğiniz an bırakabilirsiniz. Bu, kişisel bir araştırma projesidir; bir üniversite etik kurulu onayı yoktur.",
    ),
    h("p", {}, h("b", {}, "Bu çalışmanın ses dinleme deneyine daha önce katıldınız mı?")),
    secenekler(
      "katildi",
      [
        ["hayir", "Hayır"],
        ["evet", "Evet"],
      ],
      (v) => ((yanit.katildi = v), guncelle()),
    ),
    kutu("yas", "18 yaşından büyüğüm."),
    kutu("kabul", "Okudum ve katılmayı kabul ediyorum."),
    devam,
  );
  guncelle();
}

async function degerlikSorulari() {
  await yuklendi;
  const etiketler = karistir(uyaranlar.ciftler.flatMap((c) => [c.olumlu, c.olumsuz]));
  durum.puanlar = [];
  const tur = (i) => {
    if (i === etiketler.length) {
      asama("sorular");
      return gonder();
    }
    ekran(
      h("p", { class: "kucuk" }, `${i + 1} / ${etiketler.length}`),
      h("p", { class: "etiket" }, "Şu sesi duyduğunuzu hayal edin: ", h("b", {}, etiketler[i])),
      h("p", {}, h("b", {}, "Bu ses size ne kadar hoş gelir?")),
      olcek(
        "Çok rahatsız edici",
        "Çok huzur verici",
        (p) => {
          durum.puanlar.push({ etiket: etiketler[i], puan: p });
          setTimeout(() => tur(i + 1), 250);
        },
        true,
      ),
      bitirBagi(() => tur(i)),
    );
  };
  tur(0);
}

giris();
