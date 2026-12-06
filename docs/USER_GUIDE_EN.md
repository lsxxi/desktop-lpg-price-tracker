# User Guide

> Türkçe: [USER_GUIDE_TR.md](USER_GUIDE_TR.md) · The app's interface is in Turkish; Turkish labels are given in **bold** with their English meaning.

## 1. First start – choose your location

<img src="images/screenshots/01-setup-location.png" alt="Setup dialog" width="360">

1. Start the app with `run.bat`. The setup dialog (**Kurulum**) opens and loads the province list from the website (a few seconds).
2. Choose your province in **İl** (province). The districts are loaded.
3. Choose your district in **İlçe** (district).
4. Set **Fiyat kontrol aralığı** (check interval) between 5 and 120 minutes. Default: 30.
5. Click **Kaydet ve Başla** (Save and start). **İptal** (Cancel) closes the app.

Your choice is saved in `aygaz_config.json` next to the program.

## 2. Main window

<img src="images/screenshots/02-main-products.png" alt="Main window" width="560">

| Area | Meaning |
|---|---|
| Header | App name and your location (📍 province / district) |
| **Ürünler** (Products) tab | **Resim** image · **Ürün Adı** product name · **Fiyat** current price · **Eski Fiyat** previous/list price · **Değişim** change since the last check (▼ green = cheaper, ▲ red = more expensive) |
| Status line (bottom left) | Current step or result, e.g. `✅ 407 ürün (337 fiyatlı) - 14:30:00` = 407 products, 337 with a price |
| **Şimdi Kontrol Et** | Check now |
| **Arka Plana Al** | Hide the window to the tray |

Products shown without a price (**Fiyat Göster**) are items for which the website shows no price for the selected location.

## 3. What happens during a check

1. The website is loaded in a hidden browser (**Aygaz sayfası yükleniyor…**).
2. The app checks the location shown on the site and selects yours if needed (**Konum ayarlanıyor…**), then reloads the page.
3. The page is scrolled so that all products load (**Sayfa taranıyor…**).
4. Products are read (**Ürün verileri çekiliyor…**) and compared with the history.

A check usually takes 30–60 seconds. Failed steps are retried automatically; a check that takes longer than 120 seconds is cancelled and tried again at the next interval.

## 4. Notifications

<img src="images/screenshots/06-notification-popup-1.png" alt="Notification" width="340">

- After the **first** successful check the window hides to the tray and a pop-up shows the priced products.
- Later, a pop-up appears **only when a price changed**.
- The pop-up shows one product at a time (next one every 5 s, counter bottom left), closes after 30 s, and pauses while your mouse is over it. **×** closes it.

## 5. Price history

<img src="images/screenshots/03-price-history.png" alt="Price history" width="560">

The **Fiyat Geçmişi** tab lists the last 5 recorded prices of every product. The file `aygaz_price_history.json` keeps up to 100 entries per product. A new entry is added at every successful check.

## 6. System tray

Right-click the tray icon (red circle with "T"):

| Menu item | Action |
|---|---|
| 📊 **Göster** | Show the window (also: double-click the icon) |
| 🔄 **Şimdi Kontrol Et** | Check now |
| 🔍 **Debug Modu** | Toggle detailed logging (icon turns yellow with "D") |
| ⚙️ **Ayarlar** | Settings |
| ❌ **Çıkış** | Quit the app |

Closing the window with **X** does **not** quit the app; it keeps running in the tray.

## 7. Settings

<img src="images/screenshots/05-settings.png" alt="Settings" width="320">

Shows your location and lets you change the check interval. **Kaydet** saves, the new interval applies immediately.

**Changing the location:** quit the app, delete `aygaz_config.json`, start the app again.

## 8. Debug log

<img src="images/screenshots/04-debug-log.png" alt="Debug log" width="560">

- **Debug Modu Aktif** checkbox: also records detailed (debug-level) messages.
- Counters: **Hata** errors · **Uyarı** warnings · **Ardışık** consecutive errors. After 3 consecutive errors debug mode switches on automatically.
- **Temizle** clears the in-memory log, **Export** saves it as `aygaz_debug_export_<date>.txt` in the program folder.
- Warnings and errors are always written to `aygaz_debug.log`.

Before sharing a log, check it: it can contain your selected location.

## 9. Files the app creates

| File | Content | Safe to delete? |
|---|---|---|
| `aygaz_config.json` | location, interval, setup date | yes – setup runs again |
| `aygaz_price_history.json` | price history | yes – history starts again |
| `aygaz_debug.log` (+ `.1`–`.3`) | warnings and errors | yes |
| `aygaz_debug_export_*.txt` | exported logs | yes |
