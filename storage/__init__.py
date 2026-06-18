"""
Storage module - database and configuration

Модуль хранения - база данных и конфигурация
Модуль зберігання - база даних та конфігурація

FIXED: Added full type hints for all exports
"""

from typing import List, Dict, Any, Optional, Tuple, Union, Callable, TypeVar, cast

from storage.database import PasswordDB
from storage.config import Config

# ==================== EXPORTS ====================

__all__: List[str] = [
    'PasswordDB',
    'Config',
]