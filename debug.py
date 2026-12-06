#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug Modu - Hata Yakalama ve Loglama Sistemi
═══════════════════════════════════════════════════════════════════════════════

ÖZELLİKLER:
    • Otomatik hata tespiti ve loglama
    • Dosyaya log kaydetme (aygaz_debug.log)
    • Farklı log seviyeleri (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    • Hata istatistikleri ve raporlama
    • Bellek içi log tamponu (son 500 kayıt)
    • Network, JavaScript ve Parse hatalarını yakalama

KULLANIM:
    from debug import DebugLogger, get_logger
    
    logger = get_logger()
    logger.info("Bilgi mesajı")
    logger.error("Hata mesajı", exc_info=True)
    logger.debug_mode = True  # Debug modu aktif
"""

import os
import sys
import json
import traceback
import datetime as dt
from collections import deque
from typing import Optional, Dict, Any, List, Callable
from enum import Enum, auto
from functools import wraps


# ══════════════════════════════════════════════════════════════════════════════
# SABİTLER
# ══════════════════════════════════════════════════════════════════════════════

LOG_FILE = "aygaz_debug.log"
MAX_LOG_ENTRIES = 500
MAX_FILE_SIZE_MB = 10
LOG_ROTATION_COUNT = 3


class LogLevel(Enum):
    """Log seviyeleri"""
    DEBUG = auto()
    INFO = auto()
    WARNING = auto()
    ERROR = auto()
    CRITICAL = auto()
    
    def __str__(self):
        return self.name


class ErrorCategory(Enum):
    """Hata kategorileri"""
    NETWORK = "🌐 Network Hatası"
    JAVASCRIPT = "⚙️ JavaScript Hatası"
    PARSE = "📦 Parse Hatası"
    UI = "🖥️ UI Hatası"
    CONFIG = "⚙️ Yapılandırma Hatası"
    FILE = "📁 Dosya Hatası"
    GENERAL = "❓ Genel Hata"
    
    def __str__(self):
        return self.value


# ══════════════════════════════════════════════════════════════════════════════
# LOG KAYDI
# ══════════════════════════════════════════════════════════════════════════════

class LogEntry:
    """Tek bir log kaydı"""
    
    def __init__(
        self,
        level: LogLevel,
        message: str,
        category: ErrorCategory = ErrorCategory.GENERAL,
        context: Optional[Dict[str, Any]] = None,
        exception: Optional[Exception] = None,
        stack_trace: Optional[str] = None
    ):
        self.timestamp = dt.datetime.now()
        self.level = level
        self.message = message
        self.category = category
        self.context = context or {}
        self.exception = exception
        self.stack_trace = stack_trace
    
    def to_dict(self) -> Dict[str, Any]:
        """Dictionary'e çevirir"""
        return {
            'timestamp': self.timestamp.isoformat(),
            'level': self.level.name,
            'category': self.category.name,
            'message': self.message,
            'context': self.context,
            'exception': str(self.exception) if self.exception else None,
            'stack_trace': self.stack_trace
        }
    
    def format_display(self) -> str:
        """Görüntüleme için formatlı string"""
        time_str = self.timestamp.strftime("%H:%M:%S")
        level_icons = {
            LogLevel.DEBUG: "🔍",
            LogLevel.INFO: "ℹ️",
            LogLevel.WARNING: "⚠️",
            LogLevel.ERROR: "❌",
            LogLevel.CRITICAL: "🚨"
        }
        icon = level_icons.get(self.level, "📝")
        
        lines = [f"{time_str} {icon} [{self.level.name}] {self.message}"]
        
        if self.context:
            lines.append(f"    📋 Detay: {json.dumps(self.context, ensure_ascii=False, default=str)}")
        
        if self.exception:
            lines.append(f"    ⚡ Exception: {self.exception}")
        
        if self.stack_trace:
            # Stack trace'i kısalt
            trace_lines = self.stack_trace.strip().split('\n')
            if len(trace_lines) > 4:
                trace_lines = trace_lines[-4:]
            for line in trace_lines:
                lines.append(f"    │ {line.strip()}")
        
        return '\n'.join(lines)
    
    def format_file(self) -> str:
        """Dosya kaydı için formatlı string"""
        time_str = self.timestamp.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        parts = [f"[{time_str}] [{self.level.name:8}] [{self.category.name:12}] {self.message}"]
        
        if self.context:
            parts.append(f"  Context: {json.dumps(self.context, ensure_ascii=False, default=str)}")
        
        if self.exception:
            parts.append(f"  Exception: {type(self.exception).__name__}: {self.exception}")
        
        if self.stack_trace:
            parts.append(f"  Stack Trace:\n{self.stack_trace}")
        
        return '\n'.join(parts)


# ══════════════════════════════════════════════════════════════════════════════
# HATA İSTATİSTİKLERİ
# ══════════════════════════════════════════════════════════════════════════════

class ErrorStatistics:
    """Hata istatistiklerini tutar"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """İstatistikleri sıfırlar"""
        self.start_time = dt.datetime.now()
        self.counts = {level: 0 for level in LogLevel}
        self.category_counts = {cat: 0 for cat in ErrorCategory}
        self.last_errors: List[LogEntry] = []
        self.consecutive_errors = 0
        self.max_consecutive_errors = 0
        self.last_success_time: Optional[dt.datetime] = None
    
    def record_entry(self, entry: LogEntry):
        """Log kaydını istatistiklere ekler"""
        self.counts[entry.level] += 1
        self.category_counts[entry.category] += 1
        
        if entry.level in (LogLevel.ERROR, LogLevel.CRITICAL):
            self.consecutive_errors += 1
            self.max_consecutive_errors = max(self.max_consecutive_errors, self.consecutive_errors)
            self.last_errors.append(entry)
            if len(self.last_errors) > 10:
                self.last_errors.pop(0)
        elif entry.level == LogLevel.INFO:
            # Başarılı işlem
            self.consecutive_errors = 0
            self.last_success_time = dt.datetime.now()
    
    def get_summary(self) -> Dict[str, Any]:
        """İstatistik özeti döndürür"""
        uptime = dt.datetime.now() - self.start_time
        return {
            'uptime': str(uptime).split('.')[0],
            'total_errors': self.counts[LogLevel.ERROR] + self.counts[LogLevel.CRITICAL],
            'total_warnings': self.counts[LogLevel.WARNING],
            'consecutive_errors': self.consecutive_errors,
            'max_consecutive_errors': self.max_consecutive_errors,
            'last_success': self.last_success_time.strftime("%H:%M:%S") if self.last_success_time else "Henüz yok",
            'error_categories': {cat.name: count for cat, count in self.category_counts.items() if count > 0}
        }
    
    def should_enable_debug(self) -> bool:
        """Debug modunun aktif olması gerekip gerekmediğini kontrol eder"""
        # Ardışık hata sayısı tam 3'e ulaştığında tetiklenir. (>= kullanılırsa kullanıcı
        # debug modunu kapattığında bir sonraki log kaydında hemen yeniden açılıyordu.)
        return self.consecutive_errors == 3


# ══════════════════════════════════════════════════════════════════════════════
# ANA DEBUG LOGGER
# ══════════════════════════════════════════════════════════════════════════════

class DebugLogger:
    """Ana debug logger sınıfı"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self._debug_mode = False
        self._log_to_file = True
        self._min_file_level = LogLevel.WARNING
        self._min_display_level = LogLevel.INFO
        
        # Log tamponu
        self._entries: deque = deque(maxlen=MAX_LOG_ENTRIES)
        
        # İstatistikler
        self.stats = ErrorStatistics()
        
        # Callback'ler (UI güncellemesi için)
        self._on_entry_callbacks: List[Callable[[LogEntry], None]] = []
        self._on_debug_mode_change_callbacks: List[Callable[[bool], None]] = []
        
        # Log dosyası yolu
        self._log_path = self._get_log_path()
        
        # Başlangıç logu
        self.info("Debug Logger başlatıldı", category=ErrorCategory.GENERAL)
    
    def _get_log_path(self) -> str:
        """Log dosyası yolunu döndürür"""
        if getattr(sys, 'frozen', False):
            base = os.path.dirname(sys.executable)
        else:
            base = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, LOG_FILE)
    
    @property
    def debug_mode(self) -> bool:
        return self._debug_mode
    
    @debug_mode.setter
    def debug_mode(self, value: bool):
        if self._debug_mode != value:
            self._debug_mode = value
            level = LogLevel.INFO if value else LogLevel.WARNING
            self._log(
                level,
                f"Debug modu {'AKTİF' if value else 'DEVRE DIŞI'}",
                category=ErrorCategory.GENERAL
            )
            for callback in self._on_debug_mode_change_callbacks:
                try:
                    callback(value)
                except Exception:
                    pass
    
    def add_entry_callback(self, callback: Callable[[LogEntry], None]):
        """Yeni log kaydı callback'i ekler"""
        self._on_entry_callbacks.append(callback)
    
    def add_debug_mode_callback(self, callback: Callable[[bool], None]):
        """Debug modu değişiklik callback'i ekler"""
        self._on_debug_mode_change_callbacks.append(callback)
    
    def _log(
        self,
        level: LogLevel,
        message: str,
        category: ErrorCategory = ErrorCategory.GENERAL,
        context: Optional[Dict[str, Any]] = None,
        exception: Optional[Exception] = None,
        exc_info: bool = False
    ):
        """Ana loglama metodu"""
        stack_trace = None
        if exc_info and exception:
            stack_trace = ''.join(traceback.format_exception(type(exception), exception, exception.__traceback__))
        elif exc_info:
            stack_trace = traceback.format_exc()
        
        entry = LogEntry(
            level=level,
            message=message,
            category=category,
            context=context,
            exception=exception,
            stack_trace=stack_trace
        )
        
        # Tampona ekle
        self._entries.append(entry)
        
        # İstatistiklere kaydet
        self.stats.record_entry(entry)
        
        # Otomatik debug modu kontrolü (yalnızca yeni bir hata kaydında)
        if (level in (LogLevel.ERROR, LogLevel.CRITICAL)
                and self.stats.should_enable_debug() and not self._debug_mode):
            self._debug_mode = True
            self._log(
                LogLevel.WARNING,
                "⚡ Çoklu hata tespit edildi - Debug modu otomatik olarak aktifleştirildi!",
                category=ErrorCategory.GENERAL
            )
            for callback in self._on_debug_mode_change_callbacks:
                try:
                    callback(True)
                except Exception:
                    pass
        
        # Dosyaya yaz
        if self._log_to_file and level.value >= self._min_file_level.value:
            self._write_to_file(entry)
        
        # Callback'leri çağır
        for callback in self._on_entry_callbacks:
            try:
                callback(entry)
            except Exception:
                pass
        
        # Konsola yaz (debug modunda veya hata ise)
        if self._debug_mode or level.value >= LogLevel.WARNING.value:
            print(entry.format_display())
    
    def _write_to_file(self, entry: LogEntry):
        """Log dosyasına yazar"""
        try:
            # Dosya boyutu kontrolü
            if os.path.exists(self._log_path):
                size_mb = os.path.getsize(self._log_path) / (1024 * 1024)
                if size_mb > MAX_FILE_SIZE_MB:
                    self._rotate_log_file()
            
            with open(self._log_path, 'a', encoding='utf-8') as f:
                f.write(entry.format_file() + '\n' + '-' * 80 + '\n')
        except Exception as e:
            print(f"Log dosyasına yazma hatası: {e}")
    
    def _rotate_log_file(self):
        """Log dosyasını döndürür"""
        try:
            # Eski dosyaları sil
            for i in range(LOG_ROTATION_COUNT, 0, -1):
                old_file = f"{self._log_path}.{i}"
                new_file = f"{self._log_path}.{i + 1}"
                if os.path.exists(old_file):
                    if i == LOG_ROTATION_COUNT:
                        os.remove(old_file)
                    else:
                        os.rename(old_file, new_file)
            
            # Mevcut dosyayı taşı
            if os.path.exists(self._log_path):
                os.rename(self._log_path, f"{self._log_path}.1")
        except Exception as e:
            print(f"Log rotasyon hatası: {e}")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # KISA LOGLAAMA METODLARİ
    # ═══════════════════════════════════════════════════════════════════════════
    
    def debug(self, message: str, **kwargs):
        """Debug seviyesi log"""
        if self._debug_mode:
            self._log(LogLevel.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """Info seviyesi log"""
        self._log(LogLevel.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Warning seviyesi log"""
        self._log(LogLevel.WARNING, message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Error seviyesi log"""
        self._log(LogLevel.ERROR, message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Critical seviyesi log"""
        self._log(LogLevel.CRITICAL, message, **kwargs)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # KATEGORİ BAZLI LOGLAMA
    # ═══════════════════════════════════════════════════════════════════════════
    
    def network_error(self, message: str, url: str = "", status_code: int = 0, exception: Exception = None, **kwargs):
        """Network hatası loglar"""
        context = {'url': url}
        if status_code:
            context['status_code'] = status_code
        self.error(
            f"🌐 {message}",
            category=ErrorCategory.NETWORK,
            context=context,
            exception=exception,
            **kwargs
        )
    
    def javascript_error(self, message: str, js_code: str = "", result: Any = None, **kwargs):
        """JavaScript hatası loglar"""
        context = {}
        if js_code:
            context['js_code'] = js_code[:200] + '...' if len(js_code) > 200 else js_code
        if result:
            context['result'] = str(result)[:500]
        self.error(
            f"⚙️ {message}",
            category=ErrorCategory.JAVASCRIPT,
            context=context,
            **kwargs
        )
    
    def parse_error(self, message: str, data: Any = None, **kwargs):
        """Parse hatası loglar"""
        context = {}
        if data:
            context['data'] = str(data)[:500]
        self.error(
            f"📦 {message}",
            category=ErrorCategory.PARSE,
            context=context,
            **kwargs
        )
    
    def data_fetch_failed(self, reason: str, retry_count: int = 0, **kwargs):
        """Veri çekme hatası loglar"""
        self.error(
            f"❌ Veri çekilemedi: {reason}",
            category=ErrorCategory.NETWORK,
            context={'retry_count': retry_count},
            **kwargs
        )
    
    def data_fetch_success(self, product_count: int, with_price: int, **kwargs):
        """Başarılı veri çekme loglar"""
        self.info(
            f"✅ Veri başarıyla çekildi: {product_count} ürün ({with_price} fiyatlı)",
            category=ErrorCategory.GENERAL,
            context={'product_count': product_count, 'with_price': with_price}
        )
    
    # ═══════════════════════════════════════════════════════════════════════════
    # LOG SORGULAMA
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_entries(
        self,
        level: Optional[LogLevel] = None,
        category: Optional[ErrorCategory] = None,
        limit: int = 100
    ) -> List[LogEntry]:
        """Filtrelenmiş log kayıtlarını döndürür"""
        entries = list(self._entries)
        
        if level:
            entries = [e for e in entries if e.level.value >= level.value]
        
        if category:
            entries = [e for e in entries if e.category == category]
        
        return entries[-limit:]
    
    def get_recent_errors(self, limit: int = 10) -> List[LogEntry]:
        """Son hataları döndürür"""
        errors = [e for e in self._entries if e.level in (LogLevel.ERROR, LogLevel.CRITICAL)]
        return errors[-limit:]
    
    def get_formatted_log(self, limit: int = 50) -> str:
        """Formatlı log çıktısı döndürür"""
        entries = list(self._entries)[-limit:]
        if not entries:
            return "📝 Henüz log kaydı yok."
        
        lines = [
            "═" * 70,
            "🔍 DEBUG LOG - Tüp Gaz Fiyat İzleyici",
            f"📊 Debug Modu: {'AKTİF ✅' if self._debug_mode else 'DEVRE DIŞI ❌'}",
            f"📈 Toplam Kayıt: {len(self._entries)} | Gösterilen: {len(entries)}",
            "═" * 70,
            ""
        ]
        
        for entry in entries:
            lines.append(entry.format_display())
            lines.append("")
        
        # İstatistik özeti
        summary = self.stats.get_summary()
        lines.extend([
            "",
            "═" * 70,
            "📊 İSTATİSTİKLER",
            "═" * 70,
            f"⏱️ Çalışma Süresi: {summary['uptime']}",
            f"❌ Toplam Hata: {summary['total_errors']}",
            f"⚠️ Toplam Uyarı: {summary['total_warnings']}",
            f"🔄 Ardışık Hata: {summary['consecutive_errors']}",
            f"✅ Son Başarılı: {summary['last_success']}",
        ])
        
        if summary['error_categories']:
            lines.append("📁 Hata Kategorileri:")
            for cat, count in summary['error_categories'].items():
                lines.append(f"   • {cat}: {count}")
        
        return '\n'.join(lines)
    
    def export_log(self, filepath: str = None) -> str:
        """Log'u dosyaya export eder"""
        if not filepath:
            timestamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = os.path.join(os.path.dirname(self._log_path), f"aygaz_debug_export_{timestamp}.txt")
        
        try:
            content = self.get_formatted_log(limit=MAX_LOG_ENTRIES)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            self.info(f"Log export edildi: {filepath}")
            return filepath
        except Exception as e:
            self.error(f"Log export hatası: {e}", exception=e)
            return ""
    
    def clear(self):
        """Log tamponunu temizler"""
        self._entries.clear()
        self.stats.reset()
        self.info("Log tamponu temizlendi")


# ══════════════════════════════════════════════════════════════════════════════
# YARDIMCI FONKSİYONLAR
# ══════════════════════════════════════════════════════════════════════════════

def get_logger() -> DebugLogger:
    """Singleton logger instance döndürür"""
    return DebugLogger()


def log_exceptions(category: ErrorCategory = ErrorCategory.GENERAL):
    """Fonksiyon decorator'ü - exception'ları otomatik loglar"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger = get_logger()
                logger.error(
                    f"Exception in {func.__name__}: {e}",
                    category=category,
                    exception=e,
                    exc_info=True
                )
                raise
        return wrapper
    return decorator


def safe_execute(func, *args, default=None, **kwargs):
    """Güvenli fonksiyon çalıştırma - exception'ı loglar ve default döndürür"""
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger = get_logger()
        logger.error(
            f"Safe execute failed for {func.__name__}: {e}",
            exception=e,
            exc_info=True
        )
        return default
