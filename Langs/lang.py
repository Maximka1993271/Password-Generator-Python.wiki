"""
Backward compatibility wrapper for lang.py
Оборачивает новые модули для обратной совместимости
"""
from .lang_manager import (
    LANGUAGES,
    DEFAULT_LANGUAGE,
    SUPPORTED_LANGUAGES,
    LanguageManager,
    get_text,
    set_language,
    set_fallback_language,
    get_current_language,
    get_fallback_language,
)

__all__ = [
    'LANGUAGES',
    'DEFAULT_LANGUAGE',
    'SUPPORTED_LANGUAGES',
    'LanguageManager',
    'get_text',
    'set_language',
    'set_fallback_language',
    'get_current_language',
    'get_fallback_language',
]