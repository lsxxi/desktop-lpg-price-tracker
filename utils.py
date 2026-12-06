#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yardımcı Fonksiyonlar
"""

import re
import requests
from PyQt5.QtGui import QPixmap, QColor, QPainter
from PyQt5.QtCore import Qt, QObject, QUrl
from PyQt5.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply

# Debug logger
try:
    from debug import get_logger, ErrorCategory
    _logger = get_logger()
except ImportError:
    _logger = None


# İndirilen resimlerin ham verisi (URL -> bytes). Her kontrolde aynı resimleri
# tekrar indirip arayüzü dondurmamak için önbelleğe alınır.
_image_cache = {}
_HTTP_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def pixmap_from_url(url: str, size: int = 60) -> QPixmap:
    """URL'den resim indirir (önbellekli) ve QPixmap döndürür"""
    try:
        if not url:
            return create_placeholder_pixmap(size)

        data = _image_cache.get(url)
        if data is None:
            response = requests.get(url, timeout=5, headers=_HTTP_HEADERS)
            if response.status_code == 200:
                data = response.content
                _image_cache[url] = data
        else:
            response = None

        if data is not None:
            pixmap = QPixmap()
            pixmap.loadFromData(data)
            if not pixmap.isNull():
                return pixmap.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        elif response is not None:
            if _logger:
                _logger.debug(
                    f"Resim indirme başarısız - HTTP {response.status_code}",
                    category=ErrorCategory.NETWORK,
                    context={'url': url, 'status_code': response.status_code}
                )
    except requests.exceptions.Timeout as e:
        if _logger:
            _logger.network_error("Resim indirme zaman aşımı", url=url, exception=e)
    except requests.exceptions.ConnectionError as e:
        if _logger:
            _logger.network_error("Resim indirme bağlantı hatası", url=url, exception=e)
    except Exception as e:
        if _logger:
            _logger.error(f"Resim indirme hatası: {e}", exception=e, category=ErrorCategory.NETWORK)
        else:
            print(f"Resim indirme hatası: {e}")
    
    return create_placeholder_pixmap(size)


class AsyncImageLoader(QObject):
    """
    Resimleri arayüzü dondurmadan (QNetworkAccessManager ile) indirir.
    Aynı URL için bekleyen istekler birleştirilir, sonuçlar önbelleğe alınır.
    """

    MAX_CONCURRENT = 6

    def __init__(self, parent=None):
        super().__init__(parent)
        self._manager = QNetworkAccessManager(self)
        self._waiting = {}   # url -> [(size, callback), ...]
        self._queue = []     # henüz başlatılmamış URL'ler
        self._replies = {}   # url -> QNetworkReply (devam eden istekler)
        self._active = 0

    def load(self, url: str, size: int, callback):
        """callback(QPixmap) - önbellekteyse hemen, değilse indirme bitince çağrılır"""
        if not url:
            callback(create_placeholder_pixmap(size))
            return
        data = _image_cache.get(url)
        if data is not None:
            callback(_scaled_pixmap(data, size))
            return
        if url in self._waiting:
            self._waiting[url].append((size, callback))
            return
        self._waiting[url] = [(size, callback)]
        self._queue.append(url)
        self._pump()

    def _pump(self):
        while self._active < self.MAX_CONCURRENT and self._queue:
            url = self._queue.pop(0)
            request = QNetworkRequest(QUrl(url))
            request.setRawHeader(b"User-Agent", _HTTP_HEADERS["User-Agent"].encode())
            request.setAttribute(QNetworkRequest.FollowRedirectsAttribute, True)
            request.setTransferTimeout(15000)  # takılan istekler kuyruğu kilitlemesin
            reply = self._manager.get(request)
            self._active += 1
            # Python sarmalayıcısının referansı tutulmazsa çöp toplanıyor ve
            # finished sinyali bir daha gelmiyor
            self._replies[url] = reply
            reply.finished.connect(lambda r=reply, u=url: self._finished(r, u))

    def _finished(self, reply, url):
        self._active -= 1
        self._replies.pop(url, None)
        data = None
        if reply.error() == QNetworkReply.NoError:
            data = bytes(reply.readAll())
            if data:
                _image_cache[url] = data
        elif _logger:
            _logger.debug(
                f"Resim indirilemedi: {reply.errorString()}",
                category=ErrorCategory.NETWORK,
                context={'url': url}
            )
        reply.deleteLater()

        for size, callback in self._waiting.pop(url, []):
            pixmap = _scaled_pixmap(data, size) if data else create_placeholder_pixmap(size)
            try:
                callback(pixmap)
            except RuntimeError:
                pass  # Hedef widget bu arada silinmiş
        self._pump()


_async_loader = None


def get_image_loader() -> AsyncImageLoader:
    global _async_loader
    if _async_loader is None:
        _async_loader = AsyncImageLoader()
    return _async_loader


def _scaled_pixmap(data: bytes, size: int) -> QPixmap:
    pixmap = QPixmap()
    pixmap.loadFromData(data)
    if pixmap.isNull():
        return create_placeholder_pixmap(size)
    return pixmap.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)


def create_placeholder_pixmap(size: int = 60) -> QPixmap:
    """Placeholder resim oluşturur"""
    pixmap = QPixmap(size, size)
    pixmap.fill(QColor("#F5F5F5"))
    
    painter = QPainter(pixmap)
    painter.setPen(QColor("#BDBDBD"))
    painter.drawRect(0, 0, size - 1, size - 1)
    painter.drawText(pixmap.rect(), Qt.AlignCenter, "📦")
    painter.end()
    
    return pixmap


def parse_price(price_str: str) -> float:
    """Fiyat stringini float'a çevirir"""
    if not price_str:
        return 0.0
    
    try:
        # "1.090,00 TL", "51.590 TL" veya "₺1.090,00" formatlarını parse et
        cleaned = re.sub(r'[^\d,.]', '', str(price_str)).strip('.,')
        if not cleaned:
            return 0.0

        if ',' in cleaned:
            # Türk formatı: 1.234,56 -> binlik ayracı (.) kaldır, ondalık virgülü noktaya çevir
            cleaned = cleaned.replace('.', '').replace(',', '.')
        elif '.' in cleaned:
            # Sadece nokta var: "51.590" / "1.234.567" Türk binlik ayracıdır,
            # "79.90" gibi (son grup 3 hane değilse) ondalık kabul edilir
            groups = cleaned.split('.')
            if all(len(g) == 3 for g in groups[1:]):
                cleaned = ''.join(groups)

        return float(cleaned)
    except (ValueError, TypeError):
        return 0.0


def format_price(price: float) -> str:
    """Float'ı Türk Lirası formatına çevirir"""
    if price <= 0:
        return "-"
    
    try:
        # 1234.56 -> "1.234,56 TL"
        formatted = f"{price:,.2f}"
        # Amerikan formatından Türk formatına çevir
        formatted = formatted.replace(',', 'X').replace('.', ',').replace('X', '.')
        return f"{formatted} TL"
    except (ValueError, TypeError):
        return "-"
