# Kullanım Kılavuzu

> English: [USER_GUIDE_EN.md](USER_GUIDE_EN.md)

## 1. İlk açılış – konum seçimi

<img src="images/screenshots/01-setup-location.png" alt="Kurulum penceresi" width="360">

1. Uygulamayı `run.bat` ile başlatın. **Kurulum** penceresi açılır ve il listesini siteden yükler (birkaç saniye).
2. **İl** kutusundan ilinizi seçin. İlçeler yüklenir.
3. **İlçe** kutusundan ilçenizi seçin.
4. **Fiyat kontrol aralığı**nı 5–120 dakika arasında ayarlayın. Varsayılan: 30.
5. **Kaydet ve Başla**'ya tıklayın. **İptal** uygulamayı kapatır.

Seçiminiz programın yanındaki `aygaz_config.json` dosyasına kaydedilir.

## 2. Ana pencere

<img src="images/screenshots/02-main-products.png" alt="Ana pencere" width="560">

| Alan | Anlamı |
|---|---|
| Başlık | Uygulama adı ve konumunuz (📍 il / ilçe) |
| **Ürünler** sekmesi | **Resim** · **Ürün Adı** · **Fiyat** güncel fiyat · **Eski Fiyat** önceki/liste fiyatı · **Değişim** son kontrole göre fark (▼ yeşil = ucuzladı, ▲ kırmızı = pahalandı) |
| Durum satırı (sol alt) | Mevcut adım veya sonuç, ör. `✅ 407 ürün (337 fiyatlı) - 14:30:00` |
| **Şimdi Kontrol Et** | Hemen kontrol et |
| **Arka Plana Al** | Pencereyi tepsiye indir |

Fiyatsız görünen (**Fiyat Göster**) ürünler, sitenin seçili konum için fiyat göstermediği ürünlerdir.

## 3. Kontrol sırasında neler olur?

1. Site gizli bir tarayıcıda yüklenir (**Aygaz sayfası yükleniyor…**).
2. Sitede görünen konum kontrol edilir, gerekirse sizinki seçilir (**Konum ayarlanıyor…**) ve sayfa yenilenir.
3. Tüm ürünlerin yüklenmesi için sayfa kaydırılır (**Sayfa taranıyor…**).
4. Ürünler okunur (**Ürün verileri çekiliyor…**) ve geçmişle karşılaştırılır.

Bir kontrol genellikle 30–60 saniye sürer. Başarısız adımlar otomatik tekrarlanır; 120 saniyeyi aşan kontrol iptal edilir ve bir sonraki aralıkta yeniden denenir.

## 4. Bildirimler

<img src="images/screenshots/06-notification-popup-1.png" alt="Bildirim" width="340">

- **İlk** başarılı kontrolden sonra pencere tepsiye iner ve fiyatlı ürünler bildirimde gösterilir.
- Sonraki kontrollerde bildirim **yalnızca fiyat değiştiğinde** çıkar.
- Bildirim ürünleri tek tek gösterir (5 saniyede bir sonraki, sol altta sayaç), 30 saniye sonra kapanır, fare üzerindeyken bekler. **×** ile kapatılır.

## 5. Fiyat geçmişi

<img src="images/screenshots/03-price-history.png" alt="Fiyat geçmişi" width="560">

**Fiyat Geçmişi** sekmesi her ürünün son 5 kaydını listeler. `aygaz_price_history.json` dosyası ürün başına en fazla 100 kayıt tutar. Her başarılı kontrolde yeni kayıt eklenir.

## 6. Sistem tepsisi

Tepsi simgesine (içinde "A" yazan kırmızı daire) sağ tıklayın:

| Menü | İşlev |
|---|---|
| 📊 **Göster** | Pencereyi göster (simgeye çift tıklama da olur) |
| 🔄 **Şimdi Kontrol Et** | Hemen kontrol et |
| 🔍 **Debug Modu** | Ayrıntılı kaydı aç/kapat (simge sarı "D" olur) |
| ⚙️ **Ayarlar** | Ayarlar |
| ❌ **Çıkış** | Uygulamayı kapat |

Pencereyi **X** ile kapatmak uygulamayı **kapatmaz**; tepside çalışmaya devam eder.

## 7. Ayarlar

<img src="images/screenshots/05-settings.png" alt="Ayarlar" width="320">

Konumunuzu gösterir ve kontrol aralığını değiştirmenizi sağlar. **Kaydet** ile yeni aralık hemen uygulanır.

**Konumu değiştirmek:** uygulamadan çıkın, `aygaz_config.json` dosyasını silin, uygulamayı yeniden başlatın.

## 8. Debug log

<img src="images/screenshots/04-debug-log.png" alt="Debug log" width="560">

- **Debug Modu Aktif** kutusu: ayrıntılı (debug seviyesi) mesajları da kaydeder.
- Sayaçlar: **Hata** · **Uyarı** · **Ardışık** hata. Art arda 3 hatadan sonra debug modu otomatik açılır.
- **Temizle** bellekteki kaydı siler, **Export** program klasörüne `aygaz_debug_export_<tarih>.txt` olarak kaydeder.
- Uyarı ve hatalar her zaman `aygaz_debug.log` dosyasına yazılır.

Bir log dosyasını paylaşmadan önce kontrol edin: seçtiğiniz konumu içerebilir.

## 9. Uygulamanın oluşturduğu dosyalar

| Dosya | İçerik | Silinebilir mi? |
|---|---|---|
| `aygaz_config.json` | konum, aralık, kurulum tarihi | evet – kurulum tekrar açılır |
| `aygaz_price_history.json` | fiyat geçmişi | evet – geçmiş sıfırdan başlar |
| `aygaz_debug.log` (+ `.1`–`.3`) | uyarılar ve hatalar | evet |
| `aygaz_debug_export_*.txt` | dışa aktarılan loglar | evet |
