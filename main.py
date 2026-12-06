#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aygaz Fiyat İzleyici - Ana Uygulama
────────────────────────────────────────────────────────────────────────────────
ÖZELLİKLER:
    • Konum (İl/İlçe) seçimi ile tüp fiyatları
    • System Tray'de arka planda çalışma
    • MSN popup tarzında şık bildirimler
    • Fiyat değişim takibi ve bildirimi
    • Belirlenen aralıklarla otomatik kontrol

Gereken paketler:
    pip install PyQt5 PyQtWebEngine requests
────────────────────────────────────────────────────────────────────────────────
"""

import sys
import datetime as dt

from PyQt5.QtCore import Qt, QTimer, QUrl, QSize
from PyQt5.QtGui import QPixmap, QIcon, QFont, QPainter, QColor
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QSystemTrayIcon, QMenu, QAction, QDialog,
    QProgressBar, QTableWidget, QTableWidgetItem, QHeaderView,
    QTextEdit, QTabWidget, QMessageBox, QCheckBox, QFrame
)
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineScript

# Yerel modüller
from config import (
    URL, DEFAULT_CHECK_INTERVAL,
    load_config, load_price_history, save_price_history
)
from utils import parse_price, format_price, get_image_loader, create_placeholder_pixmap
from parser import (
    POLYFILL_JS, EXTRACT_PRODUCTS_JS, SCROLL_PAGE_JS, GET_CURRENT_LOCATION_JS,
    get_select_district_and_save_js
)
from webtasks import run_async_js
from popup import MSNPopupWidget
from dialogs import SetupDialog, SettingsDialog
from debug import get_logger, ErrorCategory

# Bir kontrolün en fazla süresi (takılırsa sıfırlanır)
CHECK_TIMEOUT_MS = 120 * 1000
MAX_LOAD_RETRIES = 3
MAX_EXTRACT_RETRIES = 5


# ══════════════════════════════════════════════════════════════════════════════
# POLYFILL SCRIPT ENJEKTÖRÜ
# ══════════════════════════════════════════════════════════════════════════════

def inject_polyfill_script(web_view):
    """WebEngineView'a polyfill script'i sayfa yüklenmeden önce enjekte eder"""
    script = QWebEngineScript()
    script.setName("ES2021_Polyfill")
    script.setSourceCode(POLYFILL_JS)
    script.setInjectionPoint(QWebEngineScript.DocumentCreation)  # Sayfa oluşturulurken
    script.setWorldId(QWebEngineScript.MainWorld)  # Ana dünyada çalıştır
    script.setRunsOnSubFrames(True)  # Alt frame'lerde de çalıştır
    
    # Mevcut script'leri temizle ve yenisini ekle
    web_view.page().scripts().insert(script)
    
    return script


# ══════════════════════════════════════════════════════════════════════════════
# ANA PENCERE
# ══════════════════════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    """Ana uygulama penceresi"""
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.price_history = load_price_history()
        self.current_popup = None
        self.products_cache = []
        self.first_check = True
        self.retry_count = 0
        self.load_retry_count = 0
        self.checking = False           # Kontrol sürüyor mu? (eşzamanlı kontrolü önler)
        self._page_handled = False
        self._location_reloaded = False
        self._manual_debug_change = False

        # Debug Logger
        self.logger = get_logger()
        self.logger.info("Ana pencere başlatılıyor", context={'config': config})

        self.setWindowTitle("Aygaz Fiyat İzleyici")
        self.resize(900, 650)
        self.setMinimumSize(700, 500)
        
        # System Tray
        self._setup_tray()
        
        # WebEngine - Polyfill ile
        self.web = QWebEngineView()
        self.web.setVisible(False)
        
        # Polyfill'i sayfa yüklenmeden ÖNCE enjekte et
        inject_polyfill_script(self.web)
        self.logger.debug("Polyfill script enjekte edildi")
        
        self.web.loadFinished.connect(self._page_loaded)
        
        # UI
        self._setup_ui()

        # Callback, tray ve UI hazır olduktan sonra eklenir
        self.logger.add_debug_mode_callback(self._on_debug_mode_changed)

        # Fiyat kontrol timer
        self.check_timer = QTimer(self)
        self.check_timer.timeout.connect(self.check_prices)

        # Takılan kontrolleri sıfırlayan zaman aşımı timer'ı
        self.watchdog_timer = QTimer(self)
        self.watchdog_timer.setSingleShot(True)
        self.watchdog_timer.timeout.connect(self._check_timed_out)

        # Debug log görüntüsünü toplu güncellemek için (her kayıtta yeniden çizmemek)
        self.log_refresh_timer = QTimer(self)
        self.log_refresh_timer.setSingleShot(True)
        self.log_refresh_timer.setInterval(200)
        self.log_refresh_timer.timeout.connect(self._update_debug_log_display)

        # İlk kontrolü başlat
        QTimer.singleShot(1000, self._start_monitoring)
    
    def _setup_tray(self):
        """System tray'i ayarlar"""
        self.tray_icon = QSystemTrayIcon(self)
        
        # Aygaz kırmızı ikon
        icon_pixmap = QPixmap(32, 32)
        icon_pixmap.fill(Qt.transparent)
        painter = QPainter(icon_pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor("#E53935"))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(2, 2, 28, 28)
        painter.setPen(QColor("#FFFFFF"))
        painter.setFont(QFont("Arial", 14, QFont.Bold))
        painter.drawText(icon_pixmap.rect(), Qt.AlignCenter, "A")
        painter.end()
        
        self.tray_icon.setIcon(QIcon(icon_pixmap))
        self.tray_icon.setToolTip("Aygaz Fiyat İzleyici")
        
        # Tray menüsü
        tray_menu = QMenu()
        
        show_action = QAction("📊 Göster", self)
        show_action.triggered.connect(self._show_window)
        tray_menu.addAction(show_action)
        
        check_action = QAction("🔄 Şimdi Kontrol Et", self)
        check_action.triggered.connect(self.check_prices)
        tray_menu.addAction(check_action)
        
        tray_menu.addSeparator()
        
        # Debug Modu Toggle
        self.debug_action = QAction("🔍 Debug Modu", self)
        self.debug_action.setCheckable(True)
        self.debug_action.setChecked(self.logger.debug_mode)
        self.debug_action.triggered.connect(self._toggle_debug_mode)
        tray_menu.addAction(self.debug_action)
        
        settings_action = QAction("⚙️ Ayarlar", self)
        settings_action.triggered.connect(self._show_settings)
        tray_menu.addAction(settings_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction("❌ Çıkış", self)
        quit_action.triggered.connect(self._quit_app)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self._tray_activated)
        self.tray_icon.show()
    
    def _setup_ui(self):
        """UI'ı oluşturur"""
        central = QWidget()
        self.setCentralWidget(central)
        
        layout = QVBoxLayout(central)
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("🔥 Aygaz Fiyat İzleyici")
        title.setStyleSheet("""
            QLabel {
                color: #E53935;
                font-size: 20px;
                font-weight: bold;
            }
        """)
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Konum bilgisi
        city = self.config.get('city_name', '')
        district = self.config.get('district_name', '')
        if city and district:
            location_label = QLabel(f"📍 {city} / {district}")
            location_label.setStyleSheet("color: #E53935; font-size: 12px;")
            header_layout.addWidget(location_label)
        
        layout.addLayout(header_layout)
        
        # Tab widget
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #E0E0E0;
                border-radius: 4px;
            }
            QTabBar::tab {
                padding: 8px 20px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #E53935;
                color: white;
                border-radius: 4px 4px 0 0;
            }
        """)
        
        # Ürünler sekmesi
        products_tab = QWidget()
        products_layout = QVBoxLayout(products_tab)
        
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(5)
        self.product_table.setHorizontalHeaderLabels([
            "Resim", "Ürün Adı", "Fiyat", "Eski Fiyat", "Değişim"
        ])
        self.product_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.product_table.setIconSize(QSize(50, 50))
        self.product_table.verticalHeader().setDefaultSectionSize(60)
        self.product_table.setAlternatingRowColors(True)
        self.product_table.setStyleSheet("""
            QTableWidget {
                gridline-color: #E0E0E0;
                border: none;
            }
            QTableWidget::item { padding: 5px; }
            QHeaderView::section {
                background-color: #F5F5F5;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #E0E0E0;
                font-weight: bold;
            }
        """)
        products_layout.addWidget(self.product_table)
        
        tabs.addTab(products_tab, "📦 Ürünler")
        
        # Fiyat geçmişi sekmesi
        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)
        
        self.history_text = QTextEdit()
        self.history_text.setReadOnly(True)
        self.history_text.setStyleSheet("""
            QTextEdit {
                border: none;
                font-family: 'Consolas', monospace;
                font-size: 11px;
            }
        """)
        history_layout.addWidget(self.history_text)
        
        tabs.addTab(history_tab, "📈 Fiyat Geçmişi")
        
        # Debug Log sekmesi
        debug_tab = QWidget()
        debug_layout = QVBoxLayout(debug_tab)
        
        # Debug kontrol paneli
        debug_control_layout = QHBoxLayout()
        
        self.debug_checkbox = QCheckBox("🔍 Debug Modu Aktif")
        self.debug_checkbox.setChecked(self.logger.debug_mode)
        self.debug_checkbox.stateChanged.connect(self._on_debug_checkbox_changed)
        self.debug_checkbox.setStyleSheet("""
            QCheckBox {
                font-weight: bold;
                color: #E53935;
            }
            QCheckBox::indicator:checked {
                background-color: #E53935;
            }
        """)
        debug_control_layout.addWidget(self.debug_checkbox)
        
        debug_control_layout.addStretch()
        
        # İstatistik göstergesi
        self.debug_stats_label = QLabel("📊 Hazır")
        self.debug_stats_label.setStyleSheet("color: #666; font-size: 11px;")
        debug_control_layout.addWidget(self.debug_stats_label)
        
        # Temizle butonu
        clear_log_btn = QPushButton("🗑️ Temizle")
        clear_log_btn.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #666;
                border: 1px solid #E0E0E0;
                padding: 5px 15px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #EEEEEE; }
        """)
        clear_log_btn.clicked.connect(self._clear_debug_log)
        debug_control_layout.addWidget(clear_log_btn)
        
        # Export butonu
        export_log_btn = QPushButton("💾 Export")
        export_log_btn.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #666;
                border: 1px solid #E0E0E0;
                padding: 5px 15px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #EEEEEE; }
        """)
        export_log_btn.clicked.connect(self._export_debug_log)
        debug_control_layout.addWidget(export_log_btn)
        
        debug_layout.addLayout(debug_control_layout)
        
        # Ayırıcı çizgi
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #E0E0E0;")
        debug_layout.addWidget(line)
        
        # Debug log görüntüleyici
        self.debug_log_text = QTextEdit()
        self.debug_log_text.setReadOnly(True)
        self.debug_log_text.setStyleSheet("""
            QTextEdit {
                border: none;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 11px;
                background-color: #1E1E1E;
                color: #D4D4D4;
                padding: 10px;
            }
        """)
        debug_layout.addWidget(self.debug_log_text)
        
        tabs.addTab(debug_tab, "🔍 Debug Log")
        
        # Logger callback'i ekle
        self.logger.add_entry_callback(self._on_new_log_entry)
        self._update_debug_log_display()
        
        layout.addWidget(tabs)
        
        # Alt bar
        bottom_layout = QHBoxLayout()
        
        self.status_label = QLabel("Hazırlanıyor...")
        self.status_label.setStyleSheet("color: #666; font-size: 11px;")
        bottom_layout.addWidget(self.status_label)
        
        bottom_layout.addStretch()
        
        # Kontrol butonu
        self.check_btn = QPushButton("🔄 Şimdi Kontrol Et")
        self.check_btn.setStyleSheet("""
            QPushButton {
                background-color: #E53935;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #C62828; }
            QPushButton:disabled { background-color: #BDBDBD; }
        """)
        self.check_btn.clicked.connect(self.check_prices)
        bottom_layout.addWidget(self.check_btn)
        
        # Minimize butonu
        minimize_btn = QPushButton("📥 Arka Plana Al")
        minimize_btn.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #666;
                border: 1px solid #E0E0E0;
                padding: 8px 20px;
                border-radius: 4px;
            }
            QPushButton:hover { background-color: #EEEEEE; }
        """)
        minimize_btn.clicked.connect(self._minimize_to_tray)
        bottom_layout.addWidget(minimize_btn)
        
        layout.addLayout(bottom_layout)
        
        # Progress bar
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setStyleSheet("""
            QProgressBar {
                border: 1px solid #E0E0E0;
                border-radius: 4px;
                text-align: center;
                height: 6px;
            }
            QProgressBar::chunk { background-color: #E53935; }
        """)
        layout.addWidget(self.progress)
        
        self._update_history_display()
    
    def _start_monitoring(self):
        """İzlemeyi başlatır"""
        interval_ms = self.config.get('check_interval', DEFAULT_CHECK_INTERVAL) * 60 * 1000
        self.check_timer.start(interval_ms)
        
        self.status_label.setText(f"İzleme aktif - Her {self.config.get('check_interval', DEFAULT_CHECK_INTERVAL)} dakikada bir kontrol")
        
        # İlk kontrolü yap
        self.check_prices()
    
    def check_prices(self):
        """Fiyatları kontrol eder"""
        if self.checking:
            self.logger.debug("Kontrol zaten sürüyor - yeni istek yok sayıldı")
            return

        self.logger.info("Fiyat kontrolü başlatılıyor...", category=ErrorCategory.GENERAL)

        self.checking = True
        self._page_handled = False
        self._location_reloaded = False
        self.retry_count = 0
        self.check_btn.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.status_label.setText("🌐 Aygaz sayfası yükleniyor...")

        self.watchdog_timer.start(CHECK_TIMEOUT_MS)
        self._load_page()

    def _load_page(self):
        self._page_handled = False
        self.web.setUrl(QUrl(URL))

    def _finish_check(self, status_text=None):
        """Kontrolü sonlandırır ve UI'ı serbest bırakır"""
        self.checking = False
        self.retry_count = 0
        self.load_retry_count = 0
        self.watchdog_timer.stop()
        self.check_btn.setEnabled(True)
        self.progress.setVisible(False)
        if status_text:
            self.status_label.setText(status_text)

    def _check_timed_out(self):
        if not self.checking:
            return
        self.logger.error(
            f"Fiyat kontrolü zaman aşımına uğradı ({CHECK_TIMEOUT_MS // 1000} sn)",
            category=ErrorCategory.NETWORK
        )
        self.web.stop()
        self._finish_check("❌ Kontrol zaman aşımına uğradı - bir sonraki kontrolde tekrar denenecek")

    def _page_loaded(self, ok):
        """Sayfa yüklendiğinde"""
        # loadFinished, sayfa içi yönlendirmelerde (ör. konum kaydedilince) birden
        # fazla kez tetiklenebilir; aynı kontrol için akışı yalnızca bir kez başlat.
        if not self.checking or self._page_handled:
            return

        if not ok:
            self.load_retry_count += 1
            self.logger.network_error(
                "Sayfa yüklenemedi!",
                url=URL,
                context={'retry_count': self.load_retry_count}
            )
            if self.load_retry_count < MAX_LOAD_RETRIES:
                self.status_label.setText(
                    f"❌ Sayfa yüklenemedi - yeniden deneniyor ({self.load_retry_count}/{MAX_LOAD_RETRIES})..."
                )
                QTimer.singleShot(5000, self._load_page)
            else:
                self._finish_check("❌ Sayfa yüklenemedi! İnternet bağlantınızı kontrol edin.")
            return

        self._page_handled = True
        self.load_retry_count = 0
        self.logger.debug("Sayfa başarıyla yüklendi", context={'url': URL})

        if self._location_reloaded:
            # Konum kaydedildikten sonra yenilenen sayfa: fiyatlar artık konuma göre
            self.status_label.setText("✅ Konum uygulandı - ürünler okunuyor...")
            QTimer.singleShot(2000, self._scroll_page)
        else:
            self.status_label.setText("✅ Sayfa yüklendi - Konum kontrol ediliyor...")
            # Next.js sayfasının hidrasyonu için kısa bir bekleme
            QTimer.singleShot(1500, self._check_location)

    def _location_names(self):
        """Konfigürasyondaki il/ilçe adları (site artık değer olarak adları kullanıyor)"""
        city = self.config.get('city_name') or self.config.get('city_val', '')
        district = self.config.get('district_name') or self.config.get('district_val', '')
        return str(city).strip(), str(district).strip()

    def _check_location(self):
        """Sitede seçili konum, ayarlardaki konumla aynı mı?"""
        if not self.checking:
            return
        city, district = self._location_names()
        if not city or not district:
            # Konum yoksa direkt ürünleri çek (tüp fiyatları görünmez)
            QTimer.singleShot(500, self._scroll_page)
            return

        def on_current(text):
            current = (text or '').casefold()
            if city.casefold() in current and district.casefold() in current:
                self.logger.debug("Konum zaten ayarlı", context={'location': text})
                self._scroll_page()
            else:
                self._set_location()

        self.web.page().runJavaScript(GET_CURRENT_LOCATION_JS, on_current)

    def _set_location(self):
        """İl/ilçeyi seçer, KAYDET'e basar ve sayfayı yeniler"""
        city, district = self._location_names()
        self.status_label.setText(f"📍 Konum ayarlanıyor: {city} / {district}...")
        js = get_select_district_and_save_js(district, city_name=city)
        run_async_js(self.web.page(), js, self._location_set, timeout_ms=40000)

    def _location_set(self, result):
        if not self.checking:
            return
        if not isinstance(result, dict) or not result.get('success'):
            error = result.get('error') if isinstance(result, dict) else 'Sonuç alınamadı'
            self.logger.warning(
                f"Konum ayarlanamadı: {error}",
                category=ErrorCategory.JAVASCRIPT,
                context={'location': self._location_names()}
            )
            self.status_label.setText("⚠️ Konum ayarlanamadı - mevcut fiyatlar okunuyor...")
            QTimer.singleShot(1000, self._scroll_page)
            return

        # Fiyatlar ancak sayfa yenilenince konuma göre gelir
        self.logger.debug("Konum kaydedildi, sayfa yenileniyor")
        self._location_reloaded = True
        self._page_handled = False
        self.web.reload()
    
    def _scroll_page(self):
        """Sayfayı scroll eder"""
        if not self.checking:
            return
        self.status_label.setText("📜 Sayfa taranıyor...")
        self.web.page().runJavaScript(SCROLL_PAGE_JS, lambda r: QTimer.singleShot(3000, self._extract_products))

    def _extract_products(self):
        """Ürünleri çeker"""
        if not self.checking:
            return
        self.status_label.setText("📦 Ürün verileri çekiliyor...")
        self.web.page().runJavaScript(EXTRACT_PRODUCTS_JS, self._products_received)

    def _products_received(self, result):
        """Ürünler alındığında"""
        if not self.checking:
            return  # Zaman aşımı sonrası gelen geç sonuç

        if not isinstance(result, dict) or not result.get('success'):
            error = result.get('error', 'Bilinmeyen hata') if isinstance(result, dict) else 'Sonuç alınamadı'
            
            # Debug log
            self.logger.data_fetch_failed(
                reason=error,
                retry_count=self.retry_count,
                context={'result': str(result)[:500] if result else 'None'}
            )
            
            self.status_label.setText(f"Hata: {error} - Tekrar deneniyor...")
            self.retry_count += 1

            if self.retry_count < MAX_EXTRACT_RETRIES:
                self.logger.debug(f"Yeniden deneme {self.retry_count}/{MAX_EXTRACT_RETRIES}", category=ErrorCategory.NETWORK)
                QTimer.singleShot(3000, self._extract_products)
            else:
                self.logger.error(
                    f"Maksimum deneme sayısına ulaşıldı ({self.retry_count})",
                    category=ErrorCategory.NETWORK,
                    context={'last_error': error}
                )
                self._finish_check("❌ Veriler alınamadı.")
            return

        products = result.get('products') or []
        products_with_price = [p for p in products if p.get('has_price')]

        if len(products) < 3:
            self.retry_count += 1
            self.logger.warning(
                f"Yetersiz ürün sayısı: {len(products)}",
                category=ErrorCategory.PARSE,
                context={'retry_count': self.retry_count, 'products_found': len(products)}
            )
            self.status_label.setText(f"📦 Ürünler yükleniyor... ({len(products)} bulundu)")

            if self.retry_count < MAX_EXTRACT_RETRIES:
                QTimer.singleShot(3000, self._extract_products)
            else:
                self.logger.error(
                    "Yeterli ürün bulunamadı - deneme limiti aşıldı",
                    category=ErrorCategory.PARSE
                )
                self._finish_check(f"❌ Yeterli ürün bulunamadı ({len(products)} ürün).")
            return

        # Başarılı
        self.logger.data_fetch_success(
            product_count=len(products),
            with_price=len(products_with_price)
        )

        self._finish_check()

        # Fiyat değişimlerini hesapla
        changes_detected = self._calculate_price_changes(products)
        
        # Tabloyu güncelle
        self._update_product_table(products)
        
        # Önbelleğe al
        self.products_cache = products
        
        # Fiyat geçmişini güncelle
        self._update_price_history(products)
        
        timestamp = dt.datetime.now().strftime("%H:%M:%S")
        self.status_label.setText(f"✅ {len(products)} ürün ({len(products_with_price)} fiyatlı) - {timestamp}")
        
        # İlk açılışta arka plana geç ve popup göster
        if self.first_check:
            self.first_check = False
            QTimer.singleShot(1000, lambda: self._go_background_and_show_popup(products))
        elif changes_detected:
            self.status_label.setText(f"🔔 Fiyat değişimi tespit edildi! - {timestamp}")
            QTimer.singleShot(500, lambda: self._show_popup(products))
    
    def _go_background_and_show_popup(self, products):
        """Arka plana geç ve popup göster"""
        self.hide()
        
        products_with_price = [p for p in products if p.get('has_price')]
        
        self.tray_icon.showMessage(
            "Aygaz Fiyat İzleyici",
            f"✅ {len(products)} ürün yüklendi. Arka planda izleme aktif.",
            QSystemTrayIcon.Information,
            2000
        )
        
        if products_with_price:
            QTimer.singleShot(500, lambda: self._show_popup(products_with_price))
    
    def _calculate_price_changes(self, products):
        """Fiyat değişimlerini hesaplar"""
        changes_detected = False
        
        for product in products:
            name = product.get('name', '')
            price_str = product.get('campaign_price', '')
            current_price = parse_price(price_str)
            
            if name in self.price_history and current_price > 0:
                last_price = self.price_history[name].get('last_price', 0)
                if last_price > 0:
                    change = current_price - last_price
                    if abs(change) > 0.01:
                        product['price_change'] = change
                        changes_detected = True
                    else:
                        product['price_change'] = 0
                else:
                    product['price_change'] = 0
            else:
                product['price_change'] = 0
        
        return changes_detected
    
    def _update_price_history(self, products):
        """Fiyat geçmişini günceller"""
        timestamp = dt.datetime.now().isoformat()
        
        for product in products:
            name = product.get('name', '')
            price_str = product.get('campaign_price', '')
            current_price = parse_price(price_str)
            
            if current_price > 0:
                if name not in self.price_history:
                    self.price_history[name] = {'history': [], 'last_price': current_price}
                
                self.price_history[name]['history'].append({
                    'price': current_price,
                    'timestamp': timestamp
                })
                self.price_history[name]['last_price'] = current_price
                
                if len(self.price_history[name]['history']) > 100:
                    self.price_history[name]['history'] = self.price_history[name]['history'][-100:]
        
        save_price_history(self.price_history)
        self._update_history_display()
    
    def _update_history_display(self):
        """Fiyat geçmişi görüntüsünü günceller"""
        text = "═" * 60 + "\n"
        text += "📈 AYGAZ FİYAT GEÇMİŞİ\n"
        text += "═" * 60 + "\n\n"
        
        for name, data in self.price_history.items():
            text += f"📦 {name}\n"
            text += "-" * 40 + "\n"
            
            history = data.get('history', [])[-5:]
            for entry in history:
                price = entry.get('price', 0)
                timestamp = entry.get('timestamp', '')
                try:
                    dt_obj = dt.datetime.fromisoformat(timestamp)
                    time_str = dt_obj.strftime("%d/%m/%Y %H:%M")
                except (ValueError, TypeError):
                    time_str = timestamp

                text += f"  {time_str}: {format_price(price)}\n"
            
            text += "\n"
        
        self.history_text.setPlainText(text)
    
    def _update_product_table(self, products):
        """Ürün tablosunu günceller"""
        self.product_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            # Resim
            # (resim yoksa da yer tutucu konur; aksi halde önceki kontrolden
            #  kalan başka ürünün resmi bu satırda görünmeye devam ediyordu)
            # Resimler arka planda indirilir (arayüz donmaz); önce yer tutucu gösterilir
            img_url = product.get('image', '')
            img_label = QLabel()
            img_label.setPixmap(create_placeholder_pixmap(50))
            img_label.setAlignment(Qt.AlignCenter)
            self.product_table.setCellWidget(row, 0, img_label)
            get_image_loader().load(img_url, 50, img_label.setPixmap)
            
            # Ürün adı
            name_item = QTableWidgetItem(product.get('name', ''))
            name_item.setToolTip(product.get('name', ''))
            self.product_table.setItem(row, 1, name_item)
            
            # Fiyat
            price = product.get('campaign_price', '')
            if not price:
                price = "Fiyat Göster"
            price_item = QTableWidgetItem(price)
            price_item.setForeground(QColor("#E53935"))
            price_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
            self.product_table.setItem(row, 2, price_item)
            
            # Eski fiyat
            old_price = product.get('normal_price', '-')
            old_item = QTableWidgetItem(old_price if old_price else '-')
            old_item.setForeground(QColor("#9E9E9E"))
            self.product_table.setItem(row, 3, old_item)
            
            # Değişim
            change = product.get('price_change', 0)
            if change != 0:
                if change < 0:
                    change_text = f"▼ {abs(change):.2f} TL"
                    change_color = QColor("#2E7D32")
                else:
                    change_text = f"▲ {change:.2f} TL"
                    change_color = QColor("#C62828")
            else:
                change_text = "-"
                change_color = QColor("#9E9E9E")
            
            change_item = QTableWidgetItem(change_text)
            change_item.setForeground(change_color)
            self.product_table.setItem(row, 4, change_item)
    
    def _show_popup(self, products):
        """MSN popup'ı gösterir"""
        old_popup = self.current_popup
        self.current_popup = None
        if old_popup is not None:
            # Eski popup kapanırken yeni popup referansını silmesin
            try:
                old_popup.closed.disconnect(self._popup_closed)
            except (TypeError, RuntimeError):
                pass
            try:
                old_popup.close()
            except RuntimeError:
                pass  # Zaten silinmiş

        self.current_popup = MSNPopupWidget(products)
        self.current_popup.closed.connect(self._popup_closed)
        self.current_popup.show()
    
    def _popup_closed(self):
        self.current_popup = None
    
    def _show_window(self):
        self.show()
        self.raise_()
        self.activateWindow()
    
    def _minimize_to_tray(self):
        self.hide()
        self.tray_icon.showMessage(
            "Aygaz Fiyat İzleyici",
            "Uygulama arka planda çalışmaya devam ediyor.",
            QSystemTrayIcon.Information,
            2000
        )
    
    def _tray_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self._show_window()
    
    def _show_settings(self):
        dialog = SettingsDialog(self.config, self)
        if dialog.exec_() == QDialog.Accepted:
            self.config = load_config()
            interval_ms = self.config.get('check_interval', DEFAULT_CHECK_INTERVAL) * 60 * 1000
            self.check_timer.start(interval_ms)
            self.logger.info("Ayarlar güncellendi", context={'interval': self.config.get('check_interval')})
    
    # ═══════════════════════════════════════════════════════════════════════════
    # DEBUG MODU METODLARI
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _set_debug_mode_manually(self, enabled: bool):
        """Kullanıcı tarafından debug modunu değiştirir"""
        if self.logger.debug_mode == enabled:
            return
        self._manual_debug_change = True
        try:
            self.logger.debug_mode = enabled
        finally:
            self._manual_debug_change = False

        if enabled:
            self.tray_icon.showMessage(
                "Debug Modu",
                "🔍 Debug modu aktifleştirildi. Tüm hatalar loglanacak.",
                QSystemTrayIcon.Information,
                2000
            )

    def _toggle_debug_mode(self):
        """Debug modunu toggle eder (tray menüsü)"""
        self._set_debug_mode_manually(not self.logger.debug_mode)

    def _on_debug_mode_changed(self, enabled: bool):
        """Debug modu değiştiğinde çağrılır (logger'dan)"""
        self.debug_action.setChecked(enabled)
        self.debug_checkbox.blockSignals(True)
        self.debug_checkbox.setChecked(enabled)
        self.debug_checkbox.blockSignals(False)

        # Tray ikon rengini değiştir
        self._update_tray_icon_for_debug(enabled)

        # "Otomatik aktif" uyarısı yalnızca logger kendisi açtığında gösterilir
        if enabled and not self._manual_debug_change:
            self.tray_icon.showMessage(
                "⚠️ Debug Modu Otomatik Aktif",
                "Çoklu hata tespit edildi. Debug modu otomatik olarak aktifleştirildi.",
                QSystemTrayIcon.Warning,
                3000
            )
    
    def _update_tray_icon_for_debug(self, debug_enabled: bool):
        """Debug modunda tray ikonunu günceller"""
        icon_pixmap = QPixmap(32, 32)
        icon_pixmap.fill(Qt.transparent)
        painter = QPainter(icon_pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Debug modunda sarı, normal modda kırmızı
        color = QColor("#FFC107") if debug_enabled else QColor("#E53935")
        painter.setBrush(color)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(2, 2, 28, 28)
        painter.setPen(QColor("#FFFFFF"))
        painter.setFont(QFont("Arial", 14, QFont.Bold))
        painter.drawText(icon_pixmap.rect(), Qt.AlignCenter, "D" if debug_enabled else "A")
        painter.end()
        
        self.tray_icon.setIcon(QIcon(icon_pixmap))
        self.tray_icon.setToolTip(f"Aygaz Fiyat İzleyici {'[DEBUG]' if debug_enabled else ''}")
    
    def _on_debug_checkbox_changed(self, state):
        """Debug checkbox değiştiğinde"""
        self._set_debug_mode_manually(state == Qt.Checked)
        self.debug_action.setChecked(self.logger.debug_mode)

    def _on_new_log_entry(self, entry):
        """Yeni log kaydı eklendiğinde (güncellemeler tek seferde toplanır)"""
        timer = getattr(self, 'log_refresh_timer', None)
        if timer is not None and not timer.isActive():
            timer.start()
    
    def _update_debug_log_display(self):
        """Debug log görüntüsünü günceller"""
        if not hasattr(self, 'debug_log_text'):
            return
        
        log_text = self.logger.get_formatted_log(limit=100)
        self.debug_log_text.setPlainText(log_text)
        
        # En alta scroll
        scrollbar = self.debug_log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
        # İstatistikleri güncelle
        summary = self.logger.stats.get_summary()
        stats_text = f"📊 Hata: {summary['total_errors']} | Uyarı: {summary['total_warnings']} | Ardışık: {summary['consecutive_errors']}"
        self.debug_stats_label.setText(stats_text)
    
    def _clear_debug_log(self):
        """Debug logunu temizler"""
        reply = QMessageBox.question(
            self,
            "Log Temizle",
            "Tüm debug loglarını temizlemek istediğinizden emin misiniz?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.logger.clear()
            self._update_debug_log_display()
    
    def _export_debug_log(self):
        """Debug logunu dosyaya export eder"""
        filepath = self.logger.export_log()
        if filepath:
            QMessageBox.information(
                self,
                "Export Başarılı",
                f"Debug log dosyaya kaydedildi:\n\n{filepath}",
                QMessageBox.Ok
            )
    
    def _quit_app(self):
        self.logger.info("Uygulama kapatılıyor...")
        self.check_timer.stop()
        self.watchdog_timer.stop()
        if self.current_popup is not None:
            try:
                self.current_popup.close()
            except RuntimeError:
                pass
        self.tray_icon.hide()
        QApplication.quit()
    
    def closeEvent(self, event):
        self.logger.debug("Ana pencere minimize ediliyor")
        event.ignore()
        self._minimize_to_tray()


# ══════════════════════════════════════════════════════════════════════════════
# ANA GİRİŞ NOKTASI
# ══════════════════════════════════════════════════════════════════════════════

def main():
    # Debug logger başlat
    logger = get_logger()
    logger.info("═" * 50)
    logger.info("🔥 AYGAZ FİYAT İZLEYİCİ BAŞLATILIYOR")
    logger.info("═" * 50)
    
    try:
        app = QApplication(sys.argv)
        app.setApplicationName("Aygaz Fiyat İzleyici")
        app.setQuitOnLastWindowClosed(False)
        
        # Stil
        app.setStyleSheet("""
            QWidget {
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QSpinBox, QComboBox {
                padding: 8px;
                border: 1px solid #E0E0E0;
                border-radius: 4px;
            }
        """)
        
        # Config yükle
        config = load_config()
        logger.debug("Yapılandırma yüklendi", context={'config': config})
        
        # İlk kurulum kontrolü
        if not config.get('city_val') or not config.get('district_val'):
            logger.info("İlk kurulum gerekiyor - konum seçimi bekleniyor")
            setup_dialog = SetupDialog(config)
            if setup_dialog.exec_() != QDialog.Accepted:
                logger.info("Kurulum iptal edildi - uygulama kapatılıyor")
                sys.exit(0)
            config = load_config()
        
        # Ana pencereyi başlat
        logger.info("Ana pencere başlatılıyor...")
        main_window = MainWindow(config)
        main_window.show()
        
        logger.info("✅ Uygulama başarıyla başlatıldı")
        
        sys.exit(app.exec_())
        
    except Exception as e:
        logger.critical(
            f"Kritik hata - uygulama başlatılamadı: {e}",
            exception=e,
            exc_info=True
        )
        raise


if __name__ == "__main__":
    main()
