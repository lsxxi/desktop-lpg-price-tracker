#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Documentation screenshot generator.

Opens the application's REAL windows (MainWindow, SetupDialog, SettingsDialog,
MSNPopupWidget) and fills them with SYNTHETIC demo data, then saves PNG
screenshots and an animated GIF to docs/images/screenshots/.

- No request is sent to aygaz.com.tr (monitoring and page loads are disabled).
- Your own aygaz_config.json / aygaz_price_history.json are NOT read or written.
- Product names and prices are fictional demo values.

Usage (from the project root, inside the virtual environment):
    pip install -r tools/requirements-dev.txt
    python tools/make_screenshots.py
"""

import os
import sys
import datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "images", "screenshots")
sys.path.insert(0, ROOT)
os.environ.setdefault("QT_SCALE_FACTOR", "1.5")   # sharper screenshots

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import QApplication, QTabWidget

import main as app_main
import dialogs as app_dialogs
from debug import get_logger

# ── Synthetic demo data ───────────────────────────────────────────────────────
DEMO_LOCATION = {"city_val": "Ankara", "city_name": "Ankara",
                 "district_val": "Çankaya", "district_name": "Çankaya",
                 "check_interval": 30}

DEMO_PRODUCTS = [
    # name, current price, old (list) price, last recorded price
    ("Demo Product – 12 kg Home Cylinder", "1.045,00 TL", "1.090,00 TL", 1090.0),
    ("Demo Product – 2 kg Camping Cylinder", "640,00 TL", "", 640.0),
    ("Demo Product – 24 kg Industrial Cylinder", "1.985,00 TL", "", 1950.0),
    ("Demo Product – 45 kg Propane Cylinder", "3.720,00 TL", "3.800,00 TL", 3720.0),
    ("Demo Product – Cylinder Regulator", "349,90 TL", "", 349.9),
    ("Demo Product – Portable Stove", "899,00 TL", "999,00 TL", 899.0),
]


def demo_products():
    return [{"id": str(i), "name": n, "campaign_price": p, "normal_price": o,
             "image": "", "badge": "", "link": "", "has_price": True}
            for i, (n, p, o, _) in enumerate(DEMO_PRODUCTS, 1)]


def demo_history():
    base = dt.datetime(2026, 12, 1, 9, 0)
    hist = {}
    for name, _, _, last in DEMO_PRODUCTS:
        entries = [{"price": round(last * f, 2), "timestamp": (base + dt.timedelta(hours=12 * k)).isoformat()}
                   for k, f in enumerate((1.03, 1.03, 1.0, 1.0))]
        hist[name] = {"history": entries, "last_price": last}
    return hist


# ── Disable network / file side effects (applies only inside this script) ────
app_main.load_price_history = demo_history
app_main.save_price_history = lambda h: True
app_main.MainWindow._start_monitoring = lambda self: self.status_label.setText(
    "İzleme aktif - Her 30 dakikada bir kontrol")
app_dialogs.SetupDialog._load_page = lambda self: None


def save(widget, name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    widget.grab().save(path, "PNG")
    print("saved", os.path.relpath(path, ROOT))
    return path


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet("QWidget { font-family: 'Segoe UI', Arial, sans-serif; }"
                      "QSpinBox, QComboBox { padding: 8px; border: 1px solid #E0E0E0; border-radius: 4px; }")
    get_logger().info("Demo mode: synthetic data, no network access")
    frames = []

    # 1) First-run setup dialog (province/district selection)
    setup = app_dialogs.SetupDialog(dict(DEMO_LOCATION))
    setup._on_cities_loaded({"success": True, "cities": [{"val": c, "txt": c} for c in
                             ("Adana", "Ankara", "Antalya", "Bursa", "İstanbul", "İzmir")]})
    setup.city_combo.blockSignals(True)
    setup.city_combo.setCurrentIndex(2)
    setup.city_combo.blockSignals(False)
    setup.selected_city = {"val": "Ankara", "name": "Ankara"}
    setup._on_districts_loaded({"success": True, "districts": [{"val": d, "txt": d} for d in
                                ("Altındağ", "Çankaya", "Etimesgut", "Keçiören", "Yenimahalle")]}, "Ankara")
    setup.district_combo.setCurrentIndex(2)
    setup.show(); app.processEvents()
    frames.append(save(setup, "01-setup-location.png"))
    setup.close()

    # 2) Main window: products tab, filled through the real result handler
    win = app_main.MainWindow(dict(DEMO_LOCATION))
    win.first_check = False
    win.checking = True
    win._products_received({"success": True, "products": demo_products()})
    win.status_label.setText("✅ 6 ürün (6 fiyatlı) - 14:30:00")
    win.show(); app.processEvents()
    tabs = win.findChild(QTabWidget)
    tabs.setCurrentIndex(0); app.processEvents()
    frames.append(save(win, "02-main-products.png"))

    # 3) Price history tab
    tabs.setCurrentIndex(1); app.processEvents()
    frames.append(save(win, "03-price-history.png"))

    # 4) Debug log tab
    tabs.setCurrentIndex(2); win._update_debug_log_display(); app.processEvents()
    save(win, "04-debug-log.png")

    # 5) Settings dialog
    settings = app_dialogs.SettingsDialog(dict(DEMO_LOCATION), win)
    settings.show(); app.processEvents()
    frames.append(save(settings, "05-settings.png"))
    settings.close()

    # 6) Desktop notification pop-up (price change)
    changed = [p for p in win.products_cache if p.get("price_change")]
    popup = app_main.MSNPopupWidget(changed or win.products_cache)
    popup.show(); app.processEvents()
    for i in range(len(popup.products)):
        popup.current_index = i
        popup._update_product_display(); app.processEvents()
        path = save(popup.container, f"06-notification-popup-{i + 1}.png")
        frames.append(path)
    popup.close()

    win.tray_icon.hide()
    make_gif(frames)
    app.quit()


def make_gif(paths):
    try:
        from PIL import Image
    except ImportError:
        print("Pillow not installed - GIF skipped (pip install -r tools/requirements-dev.txt)")
        return
    W, H = 960, 690
    frames = []
    for p in paths:
        img = Image.open(p).convert("RGB")
        img.thumbnail((W - 40, H - 40), Image.LANCZOS)
        canvas = Image.new("RGB", (W, H), (240, 242, 245))
        canvas.paste(img, ((W - img.width) // 2, (H - img.height) // 2))
        frames.append(canvas.convert("P", palette=Image.ADAPTIVE, colors=128))
    out = os.path.join(OUT, "demo.gif")
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=1800, loop=0, optimize=True)
    print("saved", os.path.relpath(out, ROOT), f"({os.path.getsize(out) // 1024} KB)")


if __name__ == "__main__":
    main()
