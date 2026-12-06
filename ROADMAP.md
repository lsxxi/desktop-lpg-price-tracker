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
- Tested Windows executable (PyInstaller), GPL-3.0 compliant (source link + license included) / GPL-3.0 uyumlu, test edilmiş EXE

## Under consideration / Değerlendiriliyor

- Migration from PyQt5 to Qt 6 (PyQt6 or PySide6) for a newer, still-maintained Chromium engine / Daha yeni ve güncellenen Chromium motoru için Qt 6'ya geçiş
