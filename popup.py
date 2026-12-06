#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MSN Tarzı Popup Bildirimi
"""

import datetime as dt
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QPropertyAnimation, QPoint, QEasingCurve
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGraphicsDropShadowEffect, QApplication
)

from utils import get_image_loader, create_placeholder_pixmap


class MSNPopupWidget(QWidget):
    """MSN tarzı şık bildirim popup'ı"""
    
    closed = pyqtSignal()
    
    def __init__(self, products, parent=None):
        super().__init__(parent)
        self.products = products
        self.current_index = 0
        self.image_cache = {}
        
        self.setWindowFlags(
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint | 
            Qt.Tool |
            Qt.X11BypassWindowManagerHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        
        self._setup_ui()
        self._position_popup()
        self._start_slideshow()
    
    def _setup_ui(self):
        """UI'ı oluşturur"""
        self.setFixedSize(380, 180)
        
        # Ana container
        self.container = QFrame(self)
        self.container.setGeometry(0, 0, 380, 180)
        self.container.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 12px;
                border: 1px solid #E0E0E0;
            }
        """)
        
        # Gölge efekti
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 5)
        self.container.setGraphicsEffect(shadow)
        
        # Ana layout
        main_layout = QVBoxLayout(self.container)
        main_layout.setContentsMargins(12, 10, 12, 10)
        main_layout.setSpacing(8)
        
        # Header
        header_layout = QHBoxLayout()
        
        # Aygaz kırmızı tema
        title_label = QLabel("🔥 Aygaz Fiyat Takibi")
        title_label.setStyleSheet("""
            QLabel {
                color: #E53935;
                font-size: 13px;
                font-weight: bold;
                font-family: 'Segoe UI', Arial;
            }
        """)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        # Kapatma butonu
        close_btn = QPushButton("×")
        close_btn.setFixedSize(24, 24)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                font-size: 18px;
                color: #9E9E9E;
                font-weight: bold;
            }
            QPushButton:hover {
                color: #E53935;
                background-color: #FFEBEE;
                border-radius: 12px;
            }
        """)
        close_btn.clicked.connect(self._close_popup)
        header_layout.addWidget(close_btn)
        
        main_layout.addLayout(header_layout)
        
        # İçerik alanı
        content_layout = QHBoxLayout()
        content_layout.setSpacing(12)
        
        # Ürün resmi
        self.product_image = QLabel()
        self.product_image.setFixedSize(70, 70)
        self.product_image.setAlignment(Qt.AlignCenter)
        self.product_image.setStyleSheet("""
            QLabel {
                background-color: #FAFAFA;
                border-radius: 8px;
                border: 1px solid #EEEEEE;
            }
        """)
        content_layout.addWidget(self.product_image)
        
        # Ürün bilgileri
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        
        self.product_name = QLabel()
        self.product_name.setWordWrap(True)
        self.product_name.setStyleSheet("""
            QLabel {
                color: #212121;
                font-size: 13px;
                font-weight: 500;
                font-family: 'Segoe UI', Arial;
            }
        """)
        info_layout.addWidget(self.product_name)
        
        # Fiyat satırı
        price_layout = QHBoxLayout()
        price_layout.setSpacing(8)
        
        self.price_label = QLabel()
        self.price_label.setStyleSheet("""
            QLabel {
                color: #E53935;
                font-size: 16px;
                font-weight: bold;
                font-family: 'Segoe UI', Arial;
            }
        """)
        price_layout.addWidget(self.price_label)
        
        self.old_price_label = QLabel()
        self.old_price_label.setStyleSheet("""
            QLabel {
                color: #9E9E9E;
                font-size: 12px;
                text-decoration: line-through;
                font-family: 'Segoe UI', Arial;
            }
        """)
        price_layout.addWidget(self.old_price_label)
        
        self.change_label = QLabel()
        self.change_label.setStyleSheet("""
            QLabel {
                font-size: 11px;
                font-weight: bold;
                padding: 2px 6px;
                border-radius: 4px;
            }
        """)
        price_layout.addWidget(self.change_label)
        price_layout.addStretch()
        
        info_layout.addLayout(price_layout)
        info_layout.addStretch()
        
        content_layout.addLayout(info_layout, 1)
        main_layout.addLayout(content_layout)
        
        # Footer
        footer_layout = QHBoxLayout()
        
        self.page_label = QLabel()
        self.page_label.setStyleSheet("color: #9E9E9E; font-size: 10px;")
        footer_layout.addWidget(self.page_label)
        
        footer_layout.addStretch()
        
        self.time_label = QLabel()
        self.time_label.setStyleSheet("color: #BDBDBD; font-size: 10px;")
        footer_layout.addWidget(self.time_label)
        
        main_layout.addLayout(footer_layout)
    
    def _position_popup(self):
        """Popup'ı ekranın sağ alt köşesine konumlandırır"""
        # availableGeometry: görev çubuğunu hariç tutar (popup altında kalmaz)
        screen = QApplication.primaryScreen().availableGeometry()
        x = screen.x() + screen.width() - self.width() - 20
        y = screen.y() + screen.height() - self.height() - 20
        self.move(x, y)
    
    def _start_slideshow(self):
        """Ürün slideshow'unu başlatır"""
        self._update_product_display()
        
        # Timer'lar widget'a bağlanır (parent=self) ki widget silinince onlar da silinsin
        # Otomatik geçiş timer'ı
        self.slide_timer = QTimer(self)
        self.slide_timer.timeout.connect(self._next_product)
        self.slide_timer.start(5000)
        
        # Otomatik kapanma timer'ı
        self.close_timer = QTimer(self)
        self.close_timer.timeout.connect(self._close_popup)
        self.close_timer.start(30000)
        
        # Zaman güncelleme
        self.time_timer = QTimer(self)
        self.time_timer.timeout.connect(self._update_time)
        self.time_timer.start(1000)
        self._update_time()
    
    def _update_product_display(self):
        """Mevcut ürünü gösterir"""
        if not self.products:
            return
        
        product = self.products[self.current_index]
        
        # Ürün adı
        name = product.get('name', 'Bilinmeyen Ürün')
        if len(name) > 50:
            name = name[:47] + "..."
        self.product_name.setText(name)
        
        # Fiyat
        price = product.get('campaign_price', '')
        if price:
            self.price_label.setText(price)
            font_size = 16
        else:
            self.price_label.setText("Fiyat bilgisi yok")
            font_size = 14
        # Stil her üründe yeniden ayarlanır; aksi halde "fiyat yok" stili
        # sonraki fiyatlı ürünlerde de kalıyordu
        self.price_label.setStyleSheet(f"""
            QLabel {{
                color: #E53935;
                font-size: {font_size}px;
                font-weight: bold;
                font-family: 'Segoe UI', Arial;
            }}
        """)
        
        # Eski fiyat
        old_price = product.get('normal_price', '')
        if old_price and old_price != price:
            self.old_price_label.setText(old_price)
            self.old_price_label.setVisible(True)
        else:
            self.old_price_label.setVisible(False)
        
        # Fiyat değişimi
        change = product.get('price_change', 0)
        if change != 0:
            if change < 0:
                self.change_label.setText(f"▼ {abs(change):.2f} TL")
                self.change_label.setStyleSheet("""
                    QLabel {
                        color: #FFFFFF;
                        background-color: #4CAF50;
                        font-size: 10px;
                        font-weight: bold;
                        padding: 2px 6px;
                        border-radius: 4px;
                    }
                """)
            else:
                self.change_label.setText(f"▲ {change:.2f} TL")
                self.change_label.setStyleSheet("""
                    QLabel {
                        color: #FFFFFF;
                        background-color: #F44336;
                        font-size: 10px;
                        font-weight: bold;
                        padding: 2px 6px;
                        border-radius: 4px;
                    }
                """)
            self.change_label.setVisible(True)
        else:
            self.change_label.setVisible(False)
        
        # Resim
        img_url = product.get('image', '')
        if img_url in self.image_cache:
            self.product_image.setPixmap(self.image_cache[img_url])
        else:
            # Arka planda indir; geldiğinde hâlâ aynı ürün gösteriliyorsa uygula
            self.product_image.setPixmap(create_placeholder_pixmap(60))
            index = self.current_index

            def on_loaded(pixmap, url=img_url, idx=index):
                self.image_cache[url] = pixmap
                if self.current_index == idx and not getattr(self, '_closed_emitted', False):
                    self.product_image.setPixmap(pixmap)

            get_image_loader().load(img_url, 60, on_loaded)
        
        # Sayfa numarası
        self.page_label.setText(f"{self.current_index + 1} / {len(self.products)}")
    
    def _next_product(self):
        """Sonraki ürüne geç"""
        if self.products:
            self.current_index = (self.current_index + 1) % len(self.products)
            self._update_product_display()
    
    def _update_time(self):
        """Zamanı günceller"""
        self.time_label.setText(dt.datetime.now().strftime("%H:%M"))
    
    def _stop_timers(self):
        for name in ('slide_timer', 'close_timer', 'time_timer'):
            timer = getattr(self, name, None)
            if timer is not None:
                timer.stop()

    def _close_popup(self):
        """Popup'ı kapatır"""
        self.close()

    def closeEvent(self, event):
        """Hangi yoldan kapatılırsa kapatılsın timer'ları durdur ve sinyali bir kez gönder"""
        self._stop_timers()
        if not getattr(self, '_closed_emitted', False):
            self._closed_emitted = True
            self.closed.emit()
        super().closeEvent(event)
        self.deleteLater()
    
    def enterEvent(self, event):
        """Mouse popup'a girdiğinde timer'ları durdur"""
        if hasattr(self, 'slide_timer'):
            self.slide_timer.stop()
        if hasattr(self, 'close_timer'):
            self.close_timer.stop()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Mouse popup'tan çıktığında timer'ları başlat"""
        if getattr(self, '_closed_emitted', False):
            super().leaveEvent(event)
            return
        if hasattr(self, 'slide_timer'):
            self.slide_timer.start(5000)
        if hasattr(self, 'close_timer'):
            self.close_timer.start(30000)
        super().leaveEvent(event)
