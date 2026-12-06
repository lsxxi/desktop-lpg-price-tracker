# Architecture / Mimari

> TR özet: Uygulama tek süreçli bir PyQt5 masaüstü uygulamasıdır. Gizli bir QWebEngineView (Chromium) herkese açık ürün sayfasını yükler; `parser.py` içindeki JavaScript konum formunu doldurur ve ürün/fiyat bilgilerini okur. Sonuçlar yerel JSON dosyalarına yazılır. Veritabanı, sunucu veya API anahtarı yoktur.

![Architecture diagram](images/diagrams/architecture.svg)

Diagram source (Mermaid): [images/diagrams/architecture.mmd](images/diagrams/architecture.mmd)

## 1. Overview

| Aspect | Design |
|---|---|
| Type | Single-process Windows desktop app (PyQt5), runs in the system tray |
| Data source | Public page `https://www.aygaz.com.tr/urunler`, rendered in a hidden `QWebEngineView` |
| Extraction | JavaScript injected into the page (`parser.py`) |
| Storage | Local JSON files next to the program; **no database, no server, no account, no API key** |
| Concurrency | Qt event loop only (QTimer callbacks); no threads. Images via async `QNetworkAccessManager` |

Why a browser engine instead of plain HTTP? The product page is a client-rendered (Next.js) site; prices for gas cylinders appear only after a location is selected in a React form. A real browser engine is the simplest way to run that form.

## 2. Modules

| Module | Responsibility |
|---|---|
| `main.py` | Entry point `main()`, `MainWindow`: UI (tabs, table, status), tray menu, check workflow state machine, retries, watchdog, price-change detection, history update |
| `dialogs.py` | `SetupDialog`: loads provinces/districts from the site and saves the location. `SettingsDialog`: check interval |
| `parser.py` | JavaScript strings: `POLYFILL_JS` (ES2021 features missing in the Chromium 83 engine of QtWebEngine 5.15.2), location helpers (react-select automation), `EXTRACT_PRODUCTS_JS`, `SCROLL_PAGE_JS`, `GET_CURRENT_LOCATION_JS` |
| `webtasks.py` | `run_async_js()`: QtWebEngine 5 cannot await Promises, so the async body stores its result in `window.__aygazTasks[id]` and Python polls it every 300 ms until done or timeout |
| `popup.py` | `MSNPopupWidget`: frameless, always-on-top notification in the bottom-right corner; slideshow and auto-close timers |
| `utils.py` | `AsyncImageLoader` (max 6 parallel downloads, de-duplicated, cached), `parse_price()` / `format_price()` for Turkish number format, placeholder images |
| `config.py` | Constants (`URL`, file names, default interval 30 min), load/save of config and history; base path works for source and frozen (EXE) builds |
| `debug.py` | `DebugLogger` singleton: 500-entry ring buffer, `ErrorStatistics`, auto debug mode after 3 consecutive errors, file log (WARNING+) with 10 MB rotation × 3 |

## 3. Check workflow

```mermaid
sequenceDiagram
    participant T as QTimer / user
    participant MW as MainWindow
    participant WV as QWebEngineView
    participant JS as Page JavaScript
    T->>MW: check_prices()
    MW->>WV: setUrl(/urunler)  (watchdog 120 s starts)
    WV-->>MW: loadFinished(ok)  (retry ×3 on failure)
    MW->>JS: GET_CURRENT_LOCATION_JS
    alt location differs
        MW->>JS: select province + district, click KAYDET (run_async_js)
        MW->>WV: reload()
    end
    MW->>JS: SCROLL_PAGE_JS (lazy content)
    MW->>JS: EXTRACT_PRODUCTS_JS  (retry ×5 if < 3 products)
    JS-->>MW: {success, products[]}
    MW->>MW: compare with history → table → save history
    MW-->>T: pop-up if first check or price changed
```

Guard flags: `checking` prevents overlapping checks; `_page_handled` ignores duplicate `loadFinished` signals; late results after a timeout are ignored.

## 4. Product extraction (summary)

1. Collect links matching `/urunler/…-pid-<id>` and group them by product id.
2. Name from the text link (or image `alt`); image from `src`/`data-src`.
3. Find the product card: the widest ancestor that only contains links of the same id.
4. Price: first from elements whose class contains `price-new` / `price-old`; fallback: all `TL`/`₺` amounts in the card without badges (min = current, max = old).
5. Result object per product: `id, name, campaign_price, normal_price, image, badge, link, has_price`.

> This depends on the site's CSS class names and URL pattern (`.location-selector`, `.select__control`, `.select__option`, `price-new`, `-pid-`). Site changes are the main maintenance risk.

## 5. Data formats

**`aygaz_config.json`**
```json
{ "city_val": "Ankara", "city_name": "Ankara", "district_val": "Çankaya", "district_name": "Çankaya",
  "check_interval": 30, "setup_date": "2026-12-06T12:00:00" }
```

**`aygaz_price_history.json`** – keyed by product name, last 100 entries per product
```json
{ "<product name>": { "history": [ { "price": 1045.0, "timestamp": "2026-12-02T09:00:00" } ], "last_price": 1045.0 } }
```

Samples: [`examples/`](../examples/)

## 6. External interactions and security notes

| Interaction | Details |
|---|---|
| `www.aygaz.com.tr` | page loads at the configured interval (min. 5 min), images from the product cards |
| Credentials | none – the app has no login, tokens or keys |
| Local data | plain JSON in the program folder; contains the selected location |
| Injected JS | runs only inside the hidden browser view of the target page |

See [../SECURITY.md](../SECURITY.md).

## 7. Packaging

`config.get_base_path()` and `debug.DebugLogger._get_log_path()` already support a frozen executable (`sys.frozen`), so data files are stored next to the EXE. A PyInstaller build is **not** part of this repository yet (see ROADMAP).
