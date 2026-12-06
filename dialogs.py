#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ayar ve Kurulum Dialogları - AYGAZ
"""

import datetime as dt
from PyQt5.QtCore import Qt, QTimer, QUrl
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QSpinBox, QGroupBox, QProgressBar, QMessageBox
)
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineScript

from config import APP_NAME, UNOFFICIAL_NOTE, URL, DEFAULT_CHECK_INTERVAL, save_config
from parser import (
    POLYFILL_JS, LOAD_CITIES_JS, LOAD_DISTRICTS_JS,
    get_select_city_js, get_select_district_and_save_js
)
from webtasks import run_async_js

# Debug logger
try:
    from debug import get_logger, ErrorCategory
    _logger = get_logger()
except ImportError:
    _logger = None

# İl/ilçe listesi için en fazla deneme (her deneme JS içinde ~10-30 sn bekler)
MAX_LIST_RETRIES = 5


def _inject_polyfill(web_view):
    """WebEngineView'a polyfill script'i sayfa yüklenmeden önce enjekte eder"""
    script = QWebEngineScript()
    script.setName("ES2021_Polyfill")
    script.setSourceCode(POLYFILL_JS)
    script.setInjectionPoint(QWebEngineScript.DocumentCreation)
    script.setWorldId(QWebEngineScript.MainWorld)
    script.setRunsOnSubFrames(True)
    web_view.page().scripts().insert(script)
    return script


class SetupDialog(QDialog):
    """İlk kurulum - konum seçme dialogu"""
    
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.cities = []
        self.districts = []
        self.selected_city = None
        self.selected_district = None
        self.retry_count = 0
        self.city_retry_count = 0
        self.district_retry_count = 0
        self._page_handled = False

        if _logger:
            _logger.info("Kurulum dialogu açıldı")
        
        self.setWindowTitle(f"{APP_NAME} - Kurulum")
        self.setFixedSize(500, 450)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        
        self._setup_ui()
        self._load_page()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Başlık
        title = QLabel(f"🔥 {APP_NAME} Kurulumu")
        title.setStyleSheet("""
            QLabel {
                color: #E53935;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Açıklama
        desc = QLabel("Tüp fiyatlarını görmek için lütfen konumunuzu seçin.")
        desc.setStyleSheet("color: #666; font-size: 12px;")
        desc.setAlignment(Qt.AlignCenter)
        layout.addWidget(desc)

        # Resmî olmadığına dair not
        note = QLabel(UNOFFICIAL_NOTE)
        note.setStyleSheet("color: #9E9E9E; font-size: 10px;")
        note.setAlignment(Qt.AlignCenter)
        layout.addWidget(note)

        # Konum seçimi grubu
        location_group = QGroupBox("📍 Konum Seçimi")
        location_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        location_layout = QVBoxLayout(location_group)
        
        # İl seçimi
        city_layout = QHBoxLayout()
        city_label = QLabel("İl:")
        city_label.setFixedWidth(50)
        self.city_combo = QComboBox()
        self.city_combo.setFixedHeight(35)
        self.city_combo.addItem("Yükleniyor...")
        self.city_combo.setEnabled(False)
        self.city_combo.currentIndexChanged.connect(self._on_city_changed)
        city_layout.addWidget(city_label)
        city_layout.addWidget(self.city_combo, 1)
        location_layout.addLayout(city_layout)
        
        # İlçe seçimi
        district_layout = QHBoxLayout()
        district_label = QLabel("İlçe:")
        district_label.setFixedWidth(50)
        self.district_combo = QComboBox()
        self.district_combo.setFixedHeight(35)
        self.district_combo.addItem("Önce il seçin...")
        self.district_combo.setEnabled(False)
        # Sinyal bir kez bağlanır (eskiden her ilçe yüklemesinde yeniden bağlanıyordu)
        self.district_combo.currentIndexChanged.connect(self._on_district_changed)
        district_layout.addWidget(district_label)
        district_layout.addWidget(self.district_combo, 1)
        location_layout.addLayout(district_layout)
        
        layout.addWidget(location_group)
        
        # Kontrol aralığı grubu
        interval_group = QGroupBox("⏱️ Kontrol Ayarları")
        interval_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }
        """)
        interval_layout = QHBoxLayout(interval_group)
        
        interval_label = QLabel("Fiyat kontrol aralığı:")
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(5, 120)
        self.interval_spin.setValue(self.config.get('check_interval', DEFAULT_CHECK_INTERVAL))
        self.interval_spin.setSuffix(" dakika")
        self.interval_spin.setFixedHeight(35)
        
        interval_layout.addWidget(interval_label)
        interval_layout.addWidget(self.interval_spin)
        interval_layout.addStretch()
        
        layout.addWidget(interval_group)
        
        # Progress bar
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(6)
        self.progress.setStyleSheet("""
            QProgressBar {
                border: none;
                background-color: #EEEEEE;
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background-color: #E53935;
                border-radius: 3px;
            }
        """)
        layout.addWidget(self.progress)
        
        # Durum etiketi
        self.status_label = QLabel("Sayfa yükleniyor...")
        self.status_label.setStyleSheet("color: #666; font-size: 11px;")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        # Butonlar
        btn_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("✓ Kaydet ve Başla")
        self.save_btn.setEnabled(False)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #E53935;
                color: white;
                border: none;
                padding: 12px 30px;
                font-weight: bold;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #C62828; }
            QPushButton:disabled { background-color: #BDBDBD; }
        """)
        self.save_btn.clicked.connect(self._save_and_close)
        
        cancel_btn = QPushButton("İptal")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #666;
                border: 1px solid #E0E0E0;
                padding: 12px 30px;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #EEEEEE; }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(self.save_btn)
        layout.addLayout(btn_layout)
        
        # Gizli web view - Polyfill ile
        self.web = QWebEngineView()
        self.web.setVisible(False)
        
        # Polyfill'i sayfa yüklenmeden ÖNCE enjekte et
        _inject_polyfill(self.web)
        if _logger:
            _logger.debug("Setup dialog için polyfill enjekte edildi")
        
        self.web.loadFinished.connect(self._on_page_loaded)
    
    def _load_page(self):
        """Aygaz sayfasını yükler"""
        if _logger:
            _logger.debug("Aygaz sayfası yükleniyor...", context={'url': URL})
        self.status_label.setText("🌐 aygaz.com.tr yükleniyor...")
        self.web.setUrl(QUrl(URL))
    
    def _on_page_loaded(self, ok):
        """Sayfa yüklendiğinde"""
        # Konum kaydedilince site yeniden yüklenebilir; akış yalnızca bir kez başlar
        if self._page_handled:
            return
        if not ok:
            if _logger:
                _logger.network_error(
                    "Kurulum sayfası yüklenemedi",
                    url=URL,
                    context={'retry_count': self.retry_count}
                )
            self.retry_count += 1
            if self.retry_count < 3:
                self.status_label.setText(f"❌ Sayfa yüklenemedi! Yeniden deneniyor... ({self.retry_count}/3)")
                QTimer.singleShot(3000, self._load_page)
            else:
                self.status_label.setText("❌ Sayfa yüklenemedi! Lütfen internet bağlantınızı kontrol edin.")
                self.progress.setVisible(False)
            return
        
        if _logger:
            _logger.debug("Kurulum sayfası başarıyla yüklendi")
        self._page_handled = True
        self.retry_count = 0
        self.status_label.setText("✅ Sayfa yüklendi - Konum seçici açılıyor...")

        # Next.js hidrasyonu için kısa bekleme; konum formu JS içinde açılır
        QTimer.singleShot(1500, self._load_cities)

    def _load_cities(self):
        """İl listesini yükler (konum formunu açar ve İL menüsünü okur)"""
        self.status_label.setText("📋 İl listesi yükleniyor...")
        run_async_js(self.web.page(), LOAD_CITIES_JS, self._on_cities_loaded, timeout_ms=30000)

    def _on_cities_loaded(self, result):
        """İller yüklendiğinde"""
        if isinstance(result, dict) and result.get('success'):
            self.cities = result.get('cities', [])
            
            if _logger:
                _logger.debug(f"İl listesi yüklendi: {len(self.cities)} il")
            
            self.city_combo.clear()
            self.city_combo.addItem("-- İl Seçiniz --", "")
            
            for city in self.cities:
                self.city_combo.addItem(city['txt'], city['val'])
            
            self.city_combo.setEnabled(True)
            self.progress.setVisible(False)
            self.status_label.setText("✅ İl listesi yüklendi - Lütfen il seçin")
        else:
            # Tekrar dene
            if _logger:
                _logger.warning(
                    "İl listesi yüklenemedi, yeniden deneniyor...",
                    category=ErrorCategory.JAVASCRIPT,
                    context={'result': str(result)[:200] if result else 'None'}
                )
            self.city_retry_count += 1
            if self.city_retry_count < MAX_LIST_RETRIES:
                self.status_label.setText(
                    f"⏳ İl listesi bekleniyor... ({self.city_retry_count}/{MAX_LIST_RETRIES})"
                )
                QTimer.singleShot(2000, self._load_cities)
            else:
                self.progress.setVisible(False)
                self.city_combo.clear()
                self.city_combo.addItem("İller yüklenemedi")
                self.status_label.setText(
                    "❌ İl listesi alınamadı. Site yapısı değişmiş olabilir; daha sonra tekrar deneyin."
                )
    
    def _on_city_changed(self, index):
        """İl değiştiğinde"""
        # İl değişince önceki ilçe seçimi geçersizdir
        self.selected_district = None
        self.district_retry_count = 0

        city_val = self.city_combo.currentData()
        if index <= 0 or not city_val:
            self.district_combo.clear()
            self.district_combo.addItem("Önce il seçin...")
            self.district_combo.setEnabled(False)
            self.save_btn.setEnabled(False)
            return

        city_name = self.city_combo.currentText()
        self.selected_city = {'val': city_val, 'name': city_name}
        
        self.district_combo.clear()
        self.district_combo.addItem("Yükleniyor...")
        self.district_combo.setEnabled(False)
        self.progress.setVisible(True)
        self.status_label.setText(f"📍 {city_name} için ilçeler yükleniyor...")
        
        # Sitede ili seç, ardından ilçe listesini oku
        js_code = get_select_city_js(city_val)
        run_async_js(
            self.web.page(), js_code,
            lambda r, c=city_val: self._on_city_selected(r, c),
            timeout_ms=30000
        )

    def _is_current_city(self, city_val):
        """Kullanıcı bu arada başka il seçtiyse eski sonuçlar yok sayılır"""
        return bool(self.selected_city) and self.selected_city.get('val') == city_val

    def _on_city_selected(self, result, city_val):
        if not self._is_current_city(city_val):
            return
        if not (isinstance(result, dict) and result.get('success')):
            if _logger:
                _logger.warning(
                    "Sitede il seçilemedi",
                    category=ErrorCategory.JAVASCRIPT,
                    context={'city': city_val, 'result': str(result)[:200]}
                )
        self._load_districts(city_val)

    def _load_districts(self, city_val=None):
        """İlçe listesini yükler"""
        if city_val is None:
            city_val = self.selected_city.get('val') if self.selected_city else None
        run_async_js(
            self.web.page(), LOAD_DISTRICTS_JS,
            lambda r, c=city_val: self._on_districts_loaded(r, c),
            timeout_ms=30000
        )

    def _on_districts_loaded(self, result, city_val=None):
        """İlçeler yüklendiğinde"""
        if city_val is not None and not self._is_current_city(city_val):
            return
        if isinstance(result, dict) and result.get('success'):
            self.districts = result.get('districts', [])
            
            if _logger:
                _logger.debug(
                    f"İlçe listesi yüklendi: {len(self.districts)} ilçe",
                    context={'city': self.selected_city.get('name') if self.selected_city else 'Unknown'}
                )
            
            self.district_combo.clear()
            self.district_combo.addItem("-- İlçe Seçiniz --", "")
            
            for district in self.districts:
                self.district_combo.addItem(district['txt'], district['val'])
            
            self.district_combo.setEnabled(True)
            self.district_retry_count = 0
            self.progress.setVisible(False)
            self.status_label.setText("✅ İlçe listesi yüklendi - Lütfen ilçe seçin")
        else:
            # Tekrar dene
            if _logger:
                _logger.warning(
                    "İlçe listesi yüklenemedi, yeniden deneniyor...",
                    category=ErrorCategory.JAVASCRIPT,
                    context={'result': str(result)[:200] if result else 'None'}
                )
            self.district_retry_count += 1
            if self.district_retry_count < MAX_LIST_RETRIES:
                self.status_label.setText(
                    f"⏳ İlçe listesi bekleniyor... ({self.district_retry_count}/{MAX_LIST_RETRIES})"
                )
                QTimer.singleShot(2000, lambda c=city_val: self._load_districts(c))
            else:
                self.district_retry_count = 0
                self.progress.setVisible(False)
                self.district_combo.clear()
                self.district_combo.addItem("İlçeler yüklenemedi")
                self.status_label.setText("❌ İlçe listesi alınamadı. Başka bir il seçip tekrar deneyin.")
    
    def _on_district_changed(self, index):
        """İlçe değiştiğinde"""
        if index > 0 and self.district_combo.currentData() and self.selected_city:
            district_val = self.district_combo.currentData()
            district_name = self.district_combo.currentText()
            self.selected_district = {'val': district_val, 'name': district_name}
            self.save_btn.setEnabled(True)
            self.status_label.setText(f"✅ {self.selected_city['name']} / {district_name} seçildi")
        else:
            self.selected_district = None
            self.save_btn.setEnabled(False)

    def _save_and_close(self):
        """Ayarları kaydeder ve dialogu kapatır"""
        if not self.selected_city or not self.selected_district:
            QMessageBox.warning(self, "Uyarı", "Lütfen il ve ilçe seçin!")
            return
        
        self.save_btn.setEnabled(False)
        self.progress.setVisible(True)
        self.status_label.setText("💾 Konum kaydediliyor...")
        
        # İl + ilçeyi sitede seç ve KAYDET'e bas
        js_code = get_select_district_and_save_js(
            self.selected_district['val'], city_name=self.selected_city['val']
        )
        run_async_js(self.web.page(), js_code, self._finalize_save, timeout_ms=40000)

    def _finalize_save(self, result=None):
        """Kaydetmeyi tamamlar"""
        if not (isinstance(result, dict) and result.get('success')) and _logger:
            # Ayar yine de kaydedilir; ana pencere her kontrolde konumu yeniden uygular
            _logger.warning(
                "Konum sitede kaydedilemedi (ayar yine de kaydedildi)",
                category=ErrorCategory.JAVASCRIPT,
                context={'result': str(result)[:200]}
            )
        self.config['city_val'] = self.selected_city['val']
        self.config['city_name'] = self.selected_city['name']
        self.config['district_val'] = self.selected_district['val']
        self.config['district_name'] = self.selected_district['name']
        self.config['check_interval'] = self.interval_spin.value()
        self.config['setup_date'] = dt.datetime.now().isoformat()
        
        if save_config(self.config):
            if _logger:
                _logger.info(
                    "Kurulum tamamlandı",
                    context={
                        'city': self.selected_city['name'],
                        'district': self.selected_district['name'],
                        'interval': self.interval_spin.value()
                    }
                )
            self.accept()
        else:
            if _logger:
                _logger.error("Kurulum kaydedilemedi!", category=ErrorCategory.FILE)
            QMessageBox.warning(self, "Hata", "Ayarlar kaydedilemedi!")
            self.save_btn.setEnabled(True)
            self.progress.setVisible(False)


class SettingsDialog(QDialog):
    """Ayarlar penceresi"""
    
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.setWindowTitle(f"{APP_NAME} - Ayarlar")
        self.setFixedSize(420, 280)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Başlık
        title = QLabel(f"🔥 {APP_NAME} Ayarları")
        title.setStyleSheet("color: #E53935; font-size: 16px; font-weight: bold;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Mevcut konum bilgisi
        location_info = QLabel(f"📍 Konum: {self.config.get('city_name', '-')} / {self.config.get('district_name', '-')}")
        location_info.setStyleSheet("color: #666; font-size: 12px;")
        location_info.setAlignment(Qt.AlignCenter)
        layout.addWidget(location_info)
        
        # Kontrol aralığı
        interval_group = QGroupBox("⏱️ Kontrol Ayarları")
        interval_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        interval_layout = QHBoxLayout(interval_group)
        
        interval_label = QLabel("Fiyat kontrol aralığı:")
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(5, 120)
        self.interval_spin.setValue(self.config.get('check_interval', DEFAULT_CHECK_INTERVAL))
        self.interval_spin.setSuffix(" dakika")
        
        interval_layout.addWidget(interval_label)
        interval_layout.addWidget(self.interval_spin)
        interval_layout.addStretch()
        
        layout.addWidget(interval_group)
        layout.addStretch()

        # Resmî olmadığına dair not
        note = QLabel(UNOFFICIAL_NOTE)
        note.setStyleSheet("color: #9E9E9E; font-size: 10px;")
        note.setAlignment(Qt.AlignCenter)
        note.setWordWrap(True)
        layout.addWidget(note)

        # Butonlar
        btn_layout = QHBoxLayout()

        save_btn = QPushButton("✓ Kaydet")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #E53935;
                color: white;
                border: none;
                padding: 10px 30px;
                font-weight: bold;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #C62828; }
        """)
        save_btn.clicked.connect(self._save_settings)
        
        cancel_btn = QPushButton("İptal")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #666;
                border: 1px solid #E0E0E0;
                padding: 10px 30px;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #EEEEEE; }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)
    
    def _save_settings(self):
        self.config['check_interval'] = self.interval_spin.value()
        if save_config(self.config):
            self.accept()
        else:
            QMessageBox.warning(self, "Hata", "Ayarlar kaydedilemedi!")
