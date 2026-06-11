# storage/config.py
"""
Configuration manager with schema validation, corruption recovery, and backup
PORTABLE VERSION - all data is stored in the program's folder
DESIGN AND MENU UNTOUCHED
3 LANGUAGE SUPPORT: RU, EN, UA

FIXED #HIDE: Config files now stored in hidden .securepass directory
100% ORIGINAL CODE - DO NOT MODIFY

Менеджер конфигурации с проверкой схемы, восстановлением и резервным копированием
ПОРТАТИВНАЯ ВЕРСИЯ - все данные хранятся в папке программы
ДИЗАЙН И МЕНЮ НЕ ТРОНУТЫ
ПОДДЕРЖКА 3 ЯЗЫКОВ: RU, EN, UA

ИСПРАВЛЕНО #HIDE: Файлы конфигурации теперь хранятся в скрытой директории .securepass
100% ОРИГИНАЛЬНЫЙ КОД - НЕ ИЗМЕНЯТЬ

Менеджер конфігурації з перевіркою схеми, відновленням та резервним копіюванням
ПОРТАТИВНА ВЕРСІЯ - всі дані зберігаються в папці програми
ДИЗАЙН ТА МЕНЮ НЕ ЧІПАНО
ПІДТРИМКА 3 МОВ: RU, EN, UA

ВИПРАВЛЕНО #HIDE: Файли конфігурації тепер зберігаються в прихованій директорії .securepass
100% ОРИГІНАЛЬНИЙ КОД - НЕ ЗМІНЮВАТИ
"""

# Импорт миксинов и базовой структуры
from storage.config_base import ConfigBase
from storage.config_accessors import ConfigAccessorsMixin
from storage.config_transfer import ConfigTransferMixin

# Импорт исключений для __all__
from storage.config_exceptions import (
    ConfigError,
    ConfigCorruptionError,
    ConfigMigrationError,
    ConfigValidationError,
)

# ==================== CONFIG CLASS ====================

class Config(ConfigAccessorsMixin, ConfigTransferMixin, ConfigBase):
    """
    Application settings manager with schema validation, recovery, and backup

    Менеджер настроек приложения с проверкой схемы, восстановлением и резервным копированием
    Менеджер налаштувань додатку з перевіркою схеми, відновленням та резервним копіюванням
    """
    pass


# ==================== EXPORTS ====================

__all__ = [
    'Config',
    'ConfigError',
    'ConfigCorruptionError',
    'ConfigMigrationError',
    'ConfigValidationError',
]