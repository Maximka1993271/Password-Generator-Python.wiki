"""
Core module - password generation logic

Модуль ядра - логика генерации паролей
Модуль ядра - логіка генерації паролів

FIXED: Added full type hints for all exports
"""

from typing import List, Dict, Any, Optional, Tuple, Union, Callable, TypeVar, cast

from core.generator import PasswordGenerator, StrengthCalculator

# ==================== EXPORTS ====================

__all__: List[str] = [
    'PasswordGenerator',
    'StrengthCalculator',
]