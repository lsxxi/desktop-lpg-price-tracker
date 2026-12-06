# Roadmap / Yol Haritası

Ideas for future versions. **Nothing on this list is implemented yet.** Order is not a promise.
Gelecek sürümler için fikirler. **Bu listedekilerin hiçbiri henüz uygulanmadı.** Sıralama bir taahhüt değildir.

## Next / Sıradaki

| Item | Açıklama |
|---|---|
| Change location in the Settings dialog | Konumu Ayarlar penceresinden değiştirme (şu an `aygaz_config.json` silinmeli) |
| Fix border on pop-up labels | Bildirim penceresindeki yazı çerçevelerini düzeltme (`QFrame#container` seçicisi) |
| Neutral app name in the UI | Arayüzde markadan bağımsız ad (ör. "Tüp Gaz Fiyat İzleyici") + "resmî değildir" notu |
| Unit tests for `parse_price` / `format_price` and a saved HTML fixture for extraction | Fiyat ayrıştırma için birim testleri ve kayıtlı HTML ile çıkarma testi |

## Later / Daha sonra

- Price chart per product / Ürün bazında fiyat grafiği
- Search and filter in the product table (e.g. only cylinders) / Ürün tablosunda arama ve filtre
- Export price history to CSV / Fiyat geçmişini CSV'ye aktarma
- English user interface / İngilizce arayüz
- Optional "start with Windows" / İsteğe bağlı Windows ile başlatma
- Single-instance protection / Uygulamanın iki kez açılmasını engelleme
- Tested Windows executable (PyInstaller), only after the license question is settled / Lisans konusu netleştikten sonra test edilmiş EXE

## Under consideration / Değerlendiriliyor

- Migration from PyQt5 (GPL v3) to PySide6 (LGPL v3) for more license flexibility and a newer Chromium engine / Lisans esnekliği ve yeni Chromium için PySide6'ya geçiş
