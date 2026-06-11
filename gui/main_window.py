"""
Main application window
Главное окно приложения
Головне вікно програми

FIXED #SPLIT: Split into multiple files for maintainability
- main_window_core.py - class skeleton and __init__
- main_window_ui.py - UI creation methods
- main_window_events.py - _generate, _copy, _save, _open
- main_window_helpers.py - helper methods (_update_*, _animate_*, etc.)
- main_window_cleanup.py - cleanup and shutdown methods

Исправлено #SPLIT: Разделено на несколько файлов для удобства сопровождения
Виправлено #SPLIT: Розділено на кілька файлів для зручності супроводу
"""

from gui.main_window_core import SecurePassPro, validate_password_strength, sanitize_label

__all__ = [
    'SecurePassPro',
    'CONFIG_FILE',
    'CONFIG_DIR',
    'BASE_DIR',
    'UPD_URL',
    'HISTORY_MAX',
    'validate_password_strength',
    'sanitize_label',
]

# Re-export constants from core module
# Re-экспорт констант из core модуля
# Re-експорт констант з core модуля
from gui.main_window_core import (
    CONFIG_FILE, CONFIG_DIR, BASE_DIR, UPD_URL, HISTORY_MAX
)