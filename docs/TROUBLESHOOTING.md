# Troubleshooting / Sorun Giderme

Each entry: **symptom** → cause → fix. / Her madde: **belirti** → neden → çözüm.

## Installation / Kurulum

| Symptom / Belirti | Cause → Fix / Neden → Çözüm |
|---|---|
| `setup.bat`: *64-bit Python 3.9 or newer was not found* | No suitable Python. Install 64-bit Python from python.org with **Add to PATH**. / Uygun Python yok; 64-bit Python'u **Add to PATH** ile kurun. |
| `ERROR: No matching distribution found for PyQtWebEngine` | 32-bit or very old Python. Use 64-bit Python 3.9+. / 32-bit veya çok eski Python; 64-bit 3.9+ kullanın. |
| `pip` timeout / SSL error | Network, proxy or antivirus. Retry, or `pip install --proxy http://host:port -r requirements.txt`. / Ağ, proxy veya antivirüs; tekrar deneyin. |
| `ImportError: DLL load failed` (PyQt5) | Broken install or missing Visual C++ runtime. Delete `.venv`, run `setup.bat` again; install the latest "Microsoft Visual C++ Redistributable x64". / `.venv`'i silip `setup.bat`'ı tekrar çalıştırın; VC++ Redistributable x64 kurun. |

## Start-up / Başlatma

| Symptom / Belirti | Cause → Fix / Neden → Çözüm |
|---|---|
| Double-clicking `run.bat` shows nothing | The app may already be running in the tray, or start failed silently (`pythonw`). Run `.\.venv\Scripts\python.exe main.py` in PowerShell to see the error. / Uygulama tepside olabilir; hatayı görmek için `python main.py` ile başlatın. |
| Two tray icons | The app was started twice. Quit one via **Çıkış**. / Uygulama iki kez başlatıldı. |
| Setup dialog shows *İl listesi alınamadı* | Site unreachable or its location form changed. Check that the products page (`www.aygaz.com.tr/urunler`) opens in a browser; if yes, open an issue. / Site erişilemiyor veya konum formu değişti; ürünler sayfasının tarayıcıda açıldığını kontrol edin. |

## Price checks / Fiyat kontrolü

| Symptom / Belirti | Cause → Fix / Neden → Çözüm |
|---|---|
| *Sayfa yüklenemedi! İnternet bağlantınızı kontrol edin.* | Page load failed 3 times. Check internet; the next interval retries. / Sayfa 3 kez yüklenemedi; bağlantıyı kontrol edin. |
| *Kontrol zaman aşımına uğradı* | A check took more than 120 s (slow network/site). Retried at next interval. / Kontrol 120 sn'yi aştı; sonraki aralıkta tekrar denenir. |
| *Yeterli ürün bulunamadı* / *Veriler alınamadı* | Page structure changed or loaded incompletely. Press **Şimdi Kontrol Et**; if it persists, export the debug log and open an issue. / Sayfa yapısı değişmiş olabilir; debug log ile Issue açın. |
| *Konum ayarlanamadı – mevcut fiyatlar okunuyor* | The location form could not be filled; prices may be for another location. Delete `aygaz_config.json` and select the location again. / Konum seçilemedi; `aygaz_config.json`'u silip tekrar seçin. |
| Many products show **Fiyat Göster** | No location applied on the site. Same fix as above. / Sitede konum uygulanmadı. |
| Images are grey boxes | Images not downloaded yet or blocked. Harmless; prices still work. / Resimler henüz inmedi veya engellendi; fiyatlar etkilenmez. |

## Window and notifications / Pencere ve bildirimler

| Symptom / Belirti | Cause → Fix / Neden → Çözüm |
|---|---|
| Window disappeared | It is in the tray. Windows may hide it under **^** (hidden icons); drag it to the taskbar. / Tepside; gizli simgeler **^** altında olabilir. |
| No pop-up after a check | Pop-ups appear only on the first check and when a price changes. / Bildirim yalnızca ilk kontrolde ve fiyat değişince çıkar. |
| Pop-up behind other windows / in Focus mode | Windows *Do not disturb / Focus* can suppress tray balloons. / Windows Odaklanma modu bildirimleri gizleyebilir. |

## Collecting information for an issue / Issue için bilgi toplama

1. Window → **Debug Log** tab → tick **Debug Modu Aktif** → **Şimdi Kontrol Et**.
2. After the check: **Export** → attach the created `aygaz_debug_export_*.txt`.
3. Remove anything you consider private (the file can contain your location). / Paylaşmadan önce özel bilgileri silin (konumunuz yer alabilir).
4. Add Windows version and `python --version`.
