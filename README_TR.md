<p align="center">
  <img src="docs/images/banner/banner.svg" alt="LPG Price Tracker – aygaz.com.tr üzerindeki tüp gaz fiyatlarını izleyen resmî olmayan Windows masaüstü uygulaması" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Türkçe</b>
</p>

<h1 align="center">Tüp Gaz Fiyat İzleyici (LPG Price Tracker)</h1>

<p align="center">
  <b>aygaz.com.tr</b> sitesinde yayınlanan tüp gaz fiyatlarını il ve ilçenize göre izleyen,<br>
  fiyat geçmişini bilgisayarınızda saklayan ve fiyat değişince masaüstü bildirimi gösteren Windows uygulaması.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/PyQt5-5.15-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PyQt5 5.15">
  <img src="https://img.shields.io/badge/QtWebEngine-5.15-41CD52?style=flat-square&logo=qt&logoColor=white" alt="QtWebEngine 5.15">
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D4?style=flat-square&logo=windows&logoColor=white" alt="Windows 10/11">
  <img src="https://img.shields.io/badge/S%C3%BCr%C3%BCm-1.0.0-informational?style=flat-square" alt="Sürüm 1.0.0">
  <a href="LICENSE"><img src="https://img.shields.io/badge/Lisans-GPL--3.0-blue?style=flat-square" alt="Lisans: GPL-3.0"></a>
</p>

> [!IMPORTANT]
> **Resmî olmayan proje.** Bu yazılım Aygaz A.Ş. tarafından geliştirilmemiş, onaylanmamış ve desteklenmemektedir. "Aygaz" ilgili sahibinin ticari markasıdır; burada yalnızca uygulamanın hangi herkese açık web sitesini okuduğunu belirtmek için kullanılır. Uygulamanın gösterdiği fiyatlar herkese açık siteden alınır, gecikmeli veya hatalı olabilir; fiyatı her zaman bayinizden teyit edin.
>
> **Yalnızca kişisel ve ticari olmayan kullanım içindir.** Sitedeki ürün adları, fiyatlar ve görseller Aygaz A.Ş.'ye aittir ve bu projenin lisansı kapsamında değildir.

---

## 📑 İçindekiler

- [Amaç](#-amaç) · [Çözdüğü problemler](#-çözdüğü-problemler) · [Özellikler](#-özellikler) · [Ekran görüntüleri](#️-ekran-görüntüleri)
- [Sistem gereksinimleri](#-sistem-gereksinimleri) · [Kurulum](#-kurulum) · [Hızlı başlangıç](#-hızlı-başlangıç) · [Kullanım örnekleri](#-kullanım-örnekleri)
- [Teknolojiler](#️-teknolojiler) · [Mimari](#️-mimari) · [Klasör yapısı](#-klasör-yapısı)
- [Sorun giderme](#-sorun-giderme) · [Bilinen sınırlamalar](#️-bilinen-sınırlamalar) · [Yol haritası](#️-yol-haritası)
- [Katkıda bulunma](#-katkıda-bulunma) · [Lisans](#️-lisans-ve-telif) · [Geliştirici](#-geliştirici)

## 🎯 Amaç

Türkiye'de tüp gaz fiyatları il ve ilçeye göre değişir ve zaman zaman güncellenir. Resmî site yalnızca seçtiğiniz konumun fiyatını gösterir ve fiyat değiştiğinde sizi uyarmaz.

**Tüp Gaz Fiyat İzleyici**, herkese açık `aygaz.com.tr/urunler` ürün sayfasını belirli aralıklarla arka planda kontrol eder, kayıtlı konumunuzun fiyatlarını okur ve bir değişiklik olduğunda size bildirir.

## 🧩 Çözdüğü problemler

| Problem | Uygulamanın çözümü |
|---|---|
| Fiyatlar il/ilçeye göre farklı | Fiyatları okumadan önce sitede **sizin** il ve ilçenizi seçer |
| Siteyi elle kontrol etmek gerekir | **5–120 dakikada** bir otomatik kontrol (varsayılan 30) |
| Fiyat değişiklikleri kaçırılır | Eski fiyat, yeni fiyat ve farkı içeren **masaüstü bildirimi** |
| Eski fiyatların kaydı yoktur | Ürün başına 100 kayda kadar **yerel fiyat geçmişi** |
| Tarayıcı sekmesi açık kalmalıdır | **Sistem tepsisinde** sessizce çalışır |

## ✨ Özellikler

**Konum**
- İlk açılışta **81 ili** ve seçilen ilin ilçelerini doğrudan siteden yükleyen kurulum penceresi.
- Her kontrolden önce kayıtlı konumun sitede seçili olduğunu doğrular (sitenin kendi konum formunu otomatik doldurur).

**Fiyat izleme**
- Ürünler sayfasındaki tüm ürünleri okur: ad, güncel fiyat, önceki (liste) fiyatı ve resim.
- Zamanlayıcı ile otomatik kontrol ve pencere/tepsi menüsünde **"Şimdi Kontrol Et"** düğmesi.
- Her fiyatı son kayıtlı fiyatla karşılaştırır; artışı ▲, düşüşü ▼ ile gösterir.

**Bildirimler ve sistem tepsisi**
- Sağ alt köşede bildirim penceresi: ürünleri 5 saniyede bir sırayla gösterir, 30 saniye sonra kendiliğinden kapanır, fare üzerindeyken bekler.
- İlk başarılı kontrolden sonra pencere tepsiye iner ve özet bildirim gösterilir.
- Tepsi menüsü: Göster · Şimdi Kontrol Et · Debug Modu · Ayarlar · Çıkış. Pencereyi kapatmak uygulamayı kapatmaz, tepsiye indirir.

**Veri ve güvenilirlik**
- Fiyat geçmişi `aygaz_price_history.json` dosyasına kaydedilir (ürün başına son 100 kayıt); geçmiş sekmesi her ürünün son 5 kaydını gösterir.
- Yeniden deneme: sayfa yükleme 3 kez, ürün okuma 5 kez; takılan kontrolü 120 saniyelik zaman aşımı sonlandırır.
- Ürün resimleri arka planda indirilip önbelleğe alınır; pencere donmaz.

**Tanılama**
- Yerleşik **Debug Log** sekmesi: bellekte son 500 kayıt, hata/uyarı sayaçları, temizleme ve **.txt olarak dışa aktarma**.
- Art arda 3 hatadan sonra debug modu otomatik açılır.
- Uyarı ve hatalar `aygaz_debug.log` dosyasına yazılır (10 MB'ta döndürülür, 3 dosya saklanır).

> Uygulamanın arayüzü **Türkçedir**.

## 🖼️ Ekran görüntüleri

> Tüm ekran görüntüleri, **yapay demo verileriyle** (hayalî ürün ve fiyatlar, örnek konum Ankara / Çankaya) doldurulmuş gerçek uygulama pencerelerini gösterir. [`tools/make_screenshots.py`](tools/make_screenshots.py) ile üretilmiştir.

<p align="center">
  <img src="docs/images/screenshots/demo.gif" alt="Animasyonlu tanıtım: kurulum, ürünler, fiyat geçmişi, ayarlar ve bildirim" width="720">
</p>

| Ürünler ve fiyat değişimleri | Fiyat geçmişi |
|---|---|
| <img src="docs/images/screenshots/02-main-products.png" alt="Ürün tablosu ve fiyat değişimleri" width="420"> | <img src="docs/images/screenshots/03-price-history.png" alt="Fiyat geçmişi sekmesi" width="420"> |
| **İlk açılış konum seçimi** | **Ayarlar** |
| <img src="docs/images/screenshots/01-setup-location.png" alt="İl ve ilçe seçim penceresi" width="320"> | <img src="docs/images/screenshots/05-settings.png" alt="Kontrol aralığı ayarı" width="300"> |
| **Fiyat değişim bildirimi** | **Debug log** |
| <img src="docs/images/screenshots/06-notification-popup-1.png" alt="Masaüstü bildirim penceresi" width="320"> | <img src="docs/images/screenshots/04-debug-log.png" alt="Debug log sekmesi" width="420"> |

## 💻 Sistem gereksinimleri

| Öğe | Gereksinim |
|---|---|
| İşletim sistemi | Windows 10 veya 11, **64-bit** (diğer sistemler test edilmedi) |
| Python | **3.9 veya üstü, 64-bit** — **3.11** ve **3.14** ile test edildi |
| Disk alanı | sanal ortam için yaklaşık 300 MB (Qt + Chromium motoru; ölçülen 289 MB) |
| İnternet | kurulum ve her fiyat kontrolü için gerekli |

## 📦 Kurulum

**En kolay yol (Windows):**

1. [python.org](https://www.python.org/downloads/) adresinden 64-bit Python kurun ve **"Add python.exe to PATH"** seçeneğini işaretleyin.
2. Bu depoyu indirin (**Code → Download ZIP**) ve klasöre çıkarın ya da klonlayın:
   ```powershell
   git clone https://github.com/lsxxi/desktop-lpg-price-tracker.git
   ```
3. **`setup.bat`** dosyasına çift tıklayın. `.venv` içinde sanal ortam oluşturur ve paketleri kurar (yaklaşık 110 MB indirme).

**Elle kurulum:**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Ayrıntılı rehber: [docs/INSTALLATION_TR.md](docs/INSTALLATION_TR.md)

## 🚀 Hızlı başlangıç

1. **`run.bat`** dosyasına çift tıklayın (ilk seferde `setup.bat` otomatik çalışır).
2. Kurulum penceresinde **il** ve **ilçenizi** seçin, kontrol aralığını ayarlayın ve **Kaydet ve Başla**'ya tıklayın.
3. İlk kontrol yaklaşık 30–60 saniye sürer. Ardından pencere sistem tepsisine iner ve güncel fiyatlar bildirimle gösterilir.
4. Pencereyi tekrar açmak için tepsi simgesine çift tıklayın.

## 🧭 Kullanım örnekleri

| Ne yapmak istiyorum? | Yapılacak |
|---|---|
| fiyatları hemen kontrol etmek | Tepsi simgesi → **Şimdi Kontrol Et** |
| daha seyrek kontrol etmek | Tepsi simgesi → **Ayarlar** → aralığı değiştirin (5–120 dk) |
| konumumu değiştirmek | Uygulamadan çıkın, `aygaz_config.json` dosyasını silin, yeniden başlatın → kurulum penceresi açılır |
| eski fiyatları görmek | Pencereyi açın → **Fiyat Geçmişi** sekmesi |
| sorun bildirmek | **Debug Log** sekmesi → **Export**, oluşan `.txt` dosyasını Issue'ya ekleyin |
| konsol penceresi olmadan başlatmak | `run.bat` (veya sistem Python'unu kullanan orijinal `Aygaz_Baslat.bat`) |

Adım adım rehber: [docs/USER_GUIDE_TR.md](docs/USER_GUIDE_TR.md)

## 🛠️ Teknolojiler

| Teknoloji | Kullanım amacı | Lisans |
|---|---|---|
| [Python](https://www.python.org/) 3.9+ | uygulama dili | PSF |
| [PyQt5](https://www.riverbankcomputing.com/software/pyqt/) 5.15 | masaüstü arayüzü, tepsi, zamanlayıcılar, ağ | **GPL v3** / ticari |
| [PyQtWebEngine](https://www.riverbankcomputing.com/software/pyqtwebengine/) 5.15 | siteyi işleyen gizli Chromium tarayıcı | **GPL v3** / ticari |
| Qt 5.15 (PyQt5-Qt5, PyQtWebEngine-Qt5) | çalışma zamanı kütüphaneleri | LGPL v3 |
| [requests](https://requests.readthedocs.io/) | resim indirme yardımcısı | Apache-2.0 |
| JavaScript (sayfaya enjekte) | konum seçimi ve fiyat okuma | — |

## 🏗️ Mimari

```mermaid
flowchart LR
    U([Kullanıcı]) -->|ilk açılış| SD[SetupDialog]
    SD -->|kaydet| CFG[(aygaz_config.json)]
    MW[MainWindow] -->|her N dk| WV[Gizli QWebEngineView]
    WV -->|yükler| SITE[(aygaz.com.tr/urunler)]
    WV -->|JS çalıştırır| PR[parser.py]
    MW --> PH[(aygaz_price_history.json)]
    MW --> POP[Bildirim penceresi]
    MW --> TRAY[Sistem tepsisi]
    MW --> LOG[DebugLogger] --> LF[(aygaz_debug.log)]
```

Bir kontrolün adımları: **sayfayı yükle → konumu doğrula/seç → yenile → kaydır (gecikmeli resimler) → ürünleri oku → geçmişle karşılaştır → tabloyu, geçmişi ve bildirimi güncelle.**
Modüller ve veri biçimleri: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## 📁 Klasör yapısı

```
desktop-lpg-price-tracker/
├── main.py                 # giriş noktası, MainWindow, kontrol akışı, tepsi
├── dialogs.py              # SetupDialog (konum) ve SettingsDialog (aralık)
├── parser.py               # JavaScript: polyfill, konum formu, ürün okuma
├── webtasks.py             # run_async_js – QtWebEngine'de async JS çalıştırma
├── popup.py                # MSNPopupWidget – masaüstü bildirimi
├── utils.py                # asenkron resim yükleyici, fiyat ayrıştırma/biçimlendirme
├── config.py               # sabitler, ayar ve geçmiş dosyaları
├── debug.py                # DebugLogger, hata istatistikleri, log döndürme
├── requirements.txt        # çalışma bağımlılıkları
├── setup.bat / run.bat     # Windows kurulum (venv) ve başlatıcı
├── Aygaz_Baslat.bat        # orijinal başlatıcı (sistem Python'u)
├── examples/               # yapay örnek ayar ve geçmiş dosyaları
├── tools/                  # make_screenshots.py (doküman görselleri)
└── docs/                   # rehberler, mimari, görseller
```

Çalışırken oluşan ve **asla** yüklenmeyen dosyalar: `aygaz_config.json`, `aygaz_price_history.json`, `aygaz_debug.log`.

## 🩺 Sorun giderme

| Belirti | Olası neden → çözüm |
|---|---|
| `setup.bat`: "64-bit Python 3.9 veya daha yeni bir sürüm bulunamadı" | 64-bit Python kurun, "Add to PATH" seçeneğini işaretleyin |
| "Sayfa yüklenemedi" | İnternet yok ya da site erişilemiyor → bir sonraki kontrolü bekleyin |
| "İl listesi alınamadı" / ürün bulunamadı | Sitenin sayfa yapısı muhtemelen değişti → dışa aktarılmış debug log ile Issue açın |
| Fiyatlar yanlış konum için gösteriliyor | `aygaz_config.json` dosyasını silip kurulumu tekrarlayın |
| Pencere kayboldu | Sistem tepsisindedir (gizli simgeler ^ bölümüne bakın) |

Daha fazlası: [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)

## ⚠️ Bilinen sınırlamalar

- Uygulama sitenin HTML yapısını okur. **aygaz.com.tr sayfa yapısını değiştirirse fiyat okuma, kod güncellenene kadar çalışmayabilir.**
- Aynı anda tek konum izlenir; konum yalnızca `aygaz_config.json` silinerek değiştirilebilir.
- Arama, filtreleme, grafik veya rapor ekranı yoktur; fiyat geçmişi metin olarak gösterilir ve arayüzden dışa aktarılamaz.
- Arayüz yalnızca Türkçedir. Yalnızca Windows'ta test edilmiştir.
- Fiyat geçmişi ürün adına göre tutulur; adı değişen ürün için yeni geçmiş başlar.
- Henüz otomatik test paketi yoktur.
- Küçük görsel kusur: bildirim penceresindeki yazıların çevresinde ince bir çerçeve görünür.

## 🗺️ Yol haritası

Planlanan fikirler (henüz yok): konumu Ayarlar penceresinden değiştirme, fiyat grafikleri, CSV dışa aktarma, İngilizce arayüz, Windows ile başlatma seçeneği, otomatik testler. Bkz. [ROADMAP.md](ROADMAP.md).

## 🤝 Katkıda bulunma

Hata bildirimleri ve öneriler **Issues** üzerinden kabul edilir. Önce [CONTRIBUTING.md](CONTRIBUTING.md) dosyasını okuyun. `aygaz_config.json` dosyanızı veya kişisel verilerinizi asla eklemeyin.
Yapay zekâ kodlama ajanları [AGENTS.md](AGENTS.md) ile başlamalıdır.

## ⚖️ Lisans ve telif

© 2026 Mustafa KIROĞLU. Bu proje **GNU Genel Kamu Lisansı v3.0 (GPL-3.0)** ile lisanslanmıştır – bkz. [LICENSE](LICENSE).
Yazılımı kullanabilir, inceleyebilir, değiştirebilir ve paylaşabilirsiniz; değiştirilmiş bir sürümü dağıtırsanız o sürüm de kaynak koduyla birlikte GPL-3.0 altında yayınlanmalıdır.
GPL-3.0 seçilmesinin nedeni, uygulamanın kendisi de **GPL v3 lisanslı PyQt5 / PyQtWebEngine** üzerine kurulu olmasıdır.

"Aygaz" ilgili sahibinin ticari markasıdır. Bu proje bağımsızdır ve resmî değildir. Ürün adları, fiyatlar ve görseller Aygaz A.Ş.'ye aittir; sitenin yasal uyarısı kişisel kopyaya izin verir, ticari kullanımı yasaklar. Uygulama bunları yalnızca **kişisel ve ticari olmayan** fiyat takibi için herkese açık siteden okur ve sizin bilgisayarınızda saklar; bu depoda bu içeriklerin hiçbiri yoktur (ekran görüntülerinde sentetik veri ve yer tutucu görseller kullanılmıştır). GPL-3.0 lisansı yalnızca bu projenin kodunu kapsar, sitenin içeriğini kapsamaz.

Güvenlik: [SECURITY.md](SECURITY.md)

## 👤 Geliştirici

**Mustafa KIROĞLU** · GitHub [@lsxxi](https://github.com/lsxxi)
