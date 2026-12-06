#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yapılandırma ve Sabitler - AYGAZ
"""

import os
import sys
import json

# ══════════════════════════════════════════════════════════════════════════════
# SABİTLER
# ══════════════════════════════════════════════════════════════════════════════

APP_NAME = "Tüp Gaz Fiyat İzleyici"
UNOFFICIAL_NOTE = "Resmî bir Aygaz uygulaması değildir · Fiyatlar aygaz.com.tr'den okunur"

URL = "https://www.aygaz.com.tr/urunler"
CONFIG_FILE = "aygaz_config.json"
PRICE_HISTORY_FILE = "aygaz_price_history.json"
DEFAULT_CHECK_INTERVAL = 30  # dakika

# ══════════════════════════════════════════════════════════════════════════════
# DEBUG LOGGER (lazy import)
# ══════════════════════════════════════════════════════════════════════════════

def _get_logger():
    """Debug logger'ı lazy load eder (circular import önleme)"""
    try:
        from debug import get_logger, ErrorCategory
        return get_logger(), ErrorCategory
    except ImportError:
        return None, None

# ══════════════════════════════════════════════════════════════════════════════
# DOSYA İŞLEMLERİ
# ══════════════════════════════════════════════════════════════════════════════

def get_base_path():
    """Uygulama dizinini döndürür"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def load_config():
    """Kayıtlı ayarları yükler"""
    config_path = os.path.join(get_base_path(), CONFIG_FILE)
    try:
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                logger, _ = _get_logger()
                if logger:
                    logger.debug(f"Config yüklendi: {config_path}")
                return config
    except json.JSONDecodeError as e:
        logger, ErrorCategory = _get_logger()
        if logger:
            logger.error(
                f"Config JSON parse hatası: {e}",
                category=ErrorCategory.CONFIG if ErrorCategory else None,
                exception=e
            )
        else:
            print(f"Config yükleme hatası: {e}")
    except Exception as e:
        logger, ErrorCategory = _get_logger()
        if logger:
            logger.error(
                f"Config yükleme hatası: {e}",
                category=ErrorCategory.FILE if ErrorCategory else None,
                exception=e
            )
        else:
            print(f"Config yükleme hatası: {e}")
    return {}


def save_config(config):
    """Ayarları kaydeder"""
    config_path = os.path.join(get_base_path(), CONFIG_FILE)
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        logger, _ = _get_logger()
        if logger:
            logger.debug(f"Config kaydedildi: {config_path}")
        return True
    except Exception as e:
        logger, ErrorCategory = _get_logger()
        if logger:
            logger.error(
                f"Config kaydetme hatası: {e}",
                category=ErrorCategory.FILE if ErrorCategory else None,
                exception=e
            )
        else:
            print(f"Config kaydetme hatası: {e}")
        return False


def load_price_history():
    """Fiyat geçmişini yükler"""
    history_path = os.path.join(get_base_path(), PRICE_HISTORY_FILE)
    try:
        if os.path.exists(history_path):
            with open(history_path, 'r', encoding='utf-8') as f:
                return json.load(f)
    except json.JSONDecodeError as e:
        logger, ErrorCategory = _get_logger()
        if logger:
            logger.error(
                f"Fiyat geçmişi JSON parse hatası: {e}",
                category=ErrorCategory.FILE if ErrorCategory else None,
                exception=e
            )
        else:
            print(f"Fiyat geçmişi yükleme hatası: {e}")
    except Exception as e:
        logger, ErrorCategory = _get_logger()
        if logger:
            logger.error(
                f"Fiyat geçmişi yükleme hatası: {e}",
                category=ErrorCategory.FILE if ErrorCategory else None,
                exception=e
            )
        else:
            print(f"Fiyat geçmişi yükleme hatası: {e}")
    return {}


def save_price_history(history):
    """Fiyat geçmişini kaydeder"""
    history_path = os.path.join(get_base_path(), PRICE_HISTORY_FILE)
    try:
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logger, ErrorCategory = _get_logger()
        if logger:
            logger.error(
                f"Fiyat geçmişi kaydetme hatası: {e}",
                category=ErrorCategory.FILE if ErrorCategory else None,
                exception=e
            )
        else:
            print(f"Fiyat geçmişi kaydetme hatası: {e}")
        return False
