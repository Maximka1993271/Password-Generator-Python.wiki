"""
Backward compatibility wrapper for lang.py
Оборачивает новые модули для обратной совместимости
<<<<<<< HEAD
Обгортає нові модулі для зворотної сумісності

FIXED: Added full type hints for all exports
"""

from typing import List, Dict, Any, Optional, Tuple, Union, Callable, TypeVar, cast

=======
"""
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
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

<<<<<<< HEAD
# ==================== EXPORTS ====================

__all__: List[str] = [
=======
__all__ = [
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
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