# Security Policy / Güvenlik Politikası

## Reporting a vulnerability / Güvenlik açığı bildirme

Please **do not** open a public issue for security problems. Use GitHub's **Security → Report a vulnerability** (private vulnerability reporting) on this repository if it is enabled, otherwise contact the maintainer [@lsxxi](https://github.com/lsxxi) through GitHub.
Güvenlik sorunları için lütfen herkese açık Issue **açmayın**. Etkinse depodaki **Security → Report a vulnerability** özelliğini, değilse GitHub üzerinden [@lsxxi](https://github.com/lsxxi) ile iletişime geçin.

## Supported versions / Desteklenen sürümler

| Version | Supported |
|---|---|
| 1.0.x | ✅ |

## Security model / Güvenlik modeli

| Topic | Details |
|---|---|
| Accounts & secrets | The app has **no login, no API keys, no tokens**. Nothing secret is stored. / Giriş, API anahtarı veya token yoktur. |
| Network | Connects only to `www.aygaz.com.tr` (page, scripts, images loaded by that page) and to image URLs found on it. HTTPS. / Yalnızca `www.aygaz.com.tr` ve sayfadaki resim adreslerine bağlanır. |
| Embedded browser | A hidden QtWebEngine (Chromium 83 based, Qt 5.15.2) renders the page. This engine is older than current browsers and receives no more security updates from the Qt 5 open-source line. Only the fixed URL in `config.py` is loaded. / Gömülü Chromium motoru eskidir; yalnızca `config.py` içindeki sabit adres yüklenir. |
| Injected JavaScript | Runs only in that hidden page to read prices and fill the location form. / Yalnızca gizli sayfada fiyat okumak ve konum formunu doldurmak için çalışır. |
| Local files | `aygaz_config.json` (your location), `aygaz_price_history.json`, `aygaz_debug.log` are stored **unencrypted** in the program folder. They are excluded from Git by `.gitignore`. / Yerel dosyalar şifrelenmeden saklanır ve Git dışında tutulur. |
| Request rate | Minimum interval is 5 minutes; default 30. Please keep a moderate interval to avoid unnecessary load on the website. / Siteye gereksiz yük bindirmemek için makul bir aralık kullanın. |

## For contributors / Katkıda bulunanlar için

- Never commit `aygaz_config.json`, price history, logs, `.env` files, keys or personal data.
- Do not add credentials or tracking/analytics.
- Report dependency vulnerabilities (PyQt5, PyQtWebEngine, requests) through the channel above.
