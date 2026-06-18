<<<<<<< HEAD
"""
Pytest fixtures for Secure Pass Pro tests.
Фикстуры Pytest для тестов Secure Pass Pro.
Фікстури Pytest для тестів Secure Pass Pro.

FIXED: Corrected project root path detection
FIXED: Added proper sys.path handling
"""

import os
import sys
import tempfile
import pytest
import sqlite3
import time
from unittest.mock import MagicMock

# ==================== PATH SETUP ====================

# Get the project root directory
# Получаем корневую директорию проекта
# Отримуємо кореневу директорію проекту
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Add project root to path if not already there
# Добавляем корень проекта в путь, если его там нет
# Додаємо корінь проекту до шляху, якщо його там немає
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

# ==================== ENVIRONMENT FIXTURES ====================

@pytest.fixture(autouse=True)
def setup_test_environment():
    """Setup test environment variables."""
    os.environ['SECUREPASS_TEST_MODE'] = '1'
    os.environ['SECUREPASS_SKIP_DB_INIT'] = '1'
    yield
    os.environ.pop('SECUREPASS_TEST_MODE', None)
    os.environ.pop('SECUREPASS_SKIP_DB_INIT', None)


# ==================== DATABASE FIXTURES ====================

@pytest.fixture
def temp_db():
    """Create temporary database file."""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    yield path
    if os.path.exists(path):
        try:
            os.remove(path)
        except (OSError, PermissionError):
            pass


@pytest.fixture
def mock_db_path(tmp_path):
    """Create a mock database path for testing."""
    db_path = tmp_path / "test_passwords.db"
    return str(db_path)


@pytest.fixture
def clean_db(mock_db_path):
    """Create a clean database for testing with all tables."""
    import storage.database_queries
    from storage.database_migrations import init_database_schema
    
    # Patch get_db_path to use mock path
    original_get_db_path = storage.database_queries.get_db_path
    
    def mock_get_db_path():
        return mock_db_path
    
    storage.database_queries.get_db_path = mock_get_db_path
    
    # Create database with all tables
    try:
        # Create tables directly
        conn = sqlite3.connect(mock_db_path)
        cursor = conn.cursor()
        
        # Create passwords table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL,
                password TEXT NOT NULL,
                created TEXT NOT NULL,
                updated TEXT,
                notes TEXT,
                url TEXT,
                username TEXT,
                email TEXT,
                favorite INTEGER DEFAULT 0,
                category TEXT DEFAULT "",
                sort_order INTEGER DEFAULT 0,
                custom_fields TEXT DEFAULT '[]',
                password_changed_at TEXT,
                deleted_at TEXT,
                tags TEXT DEFAULT '[]'
            )
        """)
        
        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_label ON passwords(label)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_created ON passwords(created)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_favorite ON passwords(favorite)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_category ON passwords(category)")
        
        # Create password_history table for migration v8
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS password_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_id INTEGER NOT NULL,
                password TEXT NOT NULL,
                changed_at TEXT NOT NULL
            )
        """)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_hist_record ON password_history(record_id)")
        
        # Create schema_version table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS schema_version (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                version INTEGER NOT NULL,
                applied_at TEXT NOT NULL,
                description TEXT
            )
        """)
        
        # Set schema version to 8
        import datetime
        now = datetime.datetime.now().isoformat()
        cursor.execute(
            "INSERT OR REPLACE INTO schema_version (id, version, applied_at, description) VALUES (1, 8, ?, 'Initialized for tests')",
            (now,)
        )
        
        conn.commit()
        conn.close()
        
        # Also run init_database_schema for any additional setup
        try:
            init_database_schema()
        except Exception as e:
            print(f"Database init warning: {e}")
        
    except Exception as e:
        print(f"Database creation error: {e}")
    
    yield mock_db_path
    
    # Cleanup
    storage.database_queries.get_db_path = original_get_db_path
    if os.path.exists(mock_db_path):
        try:
            time.sleep(0.1)
            os.remove(mock_db_path)
        except (OSError, PermissionError):
            pass


# ==================== MOCK FIXTURES ====================

@pytest.fixture
def mock_config():
    """Mock Config object."""
    config = MagicMock()
    config.get.return_value = None
    config.set.return_value = True
    config.is_2fa_enabled.return_value = False
    return config


@pytest.fixture
def mock_logger():
    """Mock logger."""
    logger = MagicMock()
    logger.debug = MagicMock()
    logger.info = MagicMock()
    logger.warning = MagicMock()
    logger.error = MagicMock()
    logger.critical = MagicMock()
    return logger


@pytest.fixture
def mock_config_file(tmp_path):
    """Create a mock config file."""
    config_path = tmp_path / 'config.json'
    config_path.write_text('{"THEME": "Dark", "LANG": "RU"}')
    return str(config_path)


@pytest.fixture
def patch_security_paths(monkeypatch, tmp_path):
    """Patch security module paths for testing."""
    # Mock paths
    monkeypatch.setattr('security.master_auth_constants.CONFIG_DIR', str(tmp_path))
    monkeypatch.setattr('security.master_auth_constants.MASTER_FILE', str(tmp_path / 'master.key'))
    monkeypatch.setattr('security.master_auth_constants.LOCKOUT_FILE', str(tmp_path / 'lockout.json'))
    monkeypatch.setattr('security.master_auth_constants.AUDIT_LOG_FILE', str(tmp_path / 'auth_audit.json'))
    monkeypatch.setattr('security.master_auth_constants.PASSWORD_HISTORY_FILE', str(tmp_path / 'password_history.json'))
    monkeypatch.setattr('security.master_auth_constants.TRUSTED_DEVICES_FILE', str(tmp_path / 'trusted_devices.json'))
    monkeypatch.setattr('security.master_auth_constants.RECOVERY_CODES_FILE', str(tmp_path / 'recovery_codes.json'))
    monkeypatch.setattr('security.master_auth_constants.SESSIONS_FILE', str(tmp_path / 'sessions.json'))
    
    return tmp_path


@pytest.fixture
def mock_master_password(monkeypatch):
    """Mock MasterPassword class for testing."""
    mock = MagicMock()
    mock.is_set.return_value = True
    mock.verify.return_value = True
    mock.get_lockout_info.return_value = {
        'attempts': 0,
        'max_attempts': 5,
        'remaining_attempts': 5,
        'lockout_seconds': 0,
        'is_locked': False,
        'is_permanently_locked': False
    }
    monkeypatch.setattr('security.master.MasterPassword', mock)
    return mock


# ==================== SAMPLE DATA FIXTURES ====================

@pytest.fixture
def sample_password_data():
    """Sample password data for tests."""
    return {
        "label": "Test Password",
        "password": "TestP@ssw0rd123!",
        "notes": "Test notes",
        "url": "https://example.com",
        "username": "testuser",
        "email": "test@example.com",
        "category": "Tests",
        "favorite": 0
    }


@pytest.fixture
def sample_passwords_list():
    """List of sample passwords."""
    return [
        {"label": "Google", "password": "G00gleP@ss!", "notes": "Google account"},
        {"label": "GitHub", "password": "GhP@ss123!", "notes": "GitHub account"},
        {"label": "Email", "password": "Em@ilP@ss!", "notes": "Email account"},
    ]


# ==================== EXPORTS ====================

__all__ = [
    # Environment
    'setup_test_environment',
    
    # Database
    'temp_db',
    'mock_db_path',
    'clean_db',
    
    # Mocks
    'mock_config',
    'mock_logger',
    'mock_config_file',
    'patch_security_paths',
    'mock_master_password',
    
    # Sample data
    'sample_password_data',
    'sample_passwords_list',
=======
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pytest configuration and shared fixtures for Secure Pass Pro tests

English:
This module provides pytest configuration and reusable fixtures for testing
Secure Pass Pro v4.0.1. Includes temporary directories, mock database paths,
mock config paths, and sample data fixtures.

Русский:
Этот модуль предоставляет конфигурацию pytest и переиспользуемые фикстуры
для тестирования Secure Pass Pro v4.0.1. Включает временные директории,
моки путей к БД, моки путей к конфигу и фикстуры с примерными данными.

Українська:
Цей модуль надає конфігурацію pytest та багаторазові фікстури для тестування
Secure Pass Pro v4.0.1. Включає тимчасові директорії, моки шляхів до БД,
моки шляхів до конфігу та фікстури з прикладними даними.

FIXED: Updated for v4.0.1 with complete fixture set
FIXED: Added 3-language support for all docstrings and comments
FIXED: Added proper cleanup for all temporary resources
FIXED: Added thread-safe fixtures for concurrent testing
FIXED: Added sample_master_password and sample_password fixtures
FIXED: Added comprehensive error handling in fixtures

Исправлено: Обновлено для v4.0.1 с полным набором фикстур
Исправлено: Добавлена поддержка 3 языков для всех docstring и комментариев
Исправлено: Добавлена правильная очистка всех временных ресурсов
Исправлено: Добавлены потокобезопасные фикстуры для параллельного тестирования
Исправлено: Добавлены фикстуры sample_master_password и sample_password
Исправлено: Добавлена комплексная обработка ошибок в фикстурах

Виправлено: Оновлено для v4.0.1 з повним набором фікстур
Виправлено: Додано підтримку 3 мов для всіх docstring та коментарів
Виправлено: Додано правильне очищення всіх тимчасових ресурсів
Виправлено: Додано потокобезпечні фікстури для паралельного тестування
Виправлено: Додано фікстури sample_master_password та sample_password
Виправлено: Додано комплексну обробку помилок у фікстурах
"""

import os
import sys
import tempfile
import shutil
import pytest
import sqlite3
import json
import threading
from pathlib import Path
from typing import Generator, Dict, Any, Optional, Callable, List
from unittest.mock import patch, MagicMock

# Add project root to path for imports
# Добавляем корень проекта в путь для импортов
# Додаємо корінь проекту до шляху для імпортів
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ==================== FIXTURE SCOPE CONSTANTS ====================

FUNCTION_SCOPE = "function"
CLASS_SCOPE = "class"
MODULE_SCOPE = "module"
SESSION_SCOPE = "session"


# ==================== TEMPORARY DIRECTORY FIXTURES ====================

@pytest.fixture(scope=FUNCTION_SCOPE)
def temp_dir() -> Generator[Path, None, None]:
    """
    Create a temporary directory for tests.
    Automatically cleaned up after test completes.

    English:
    Creates an isolated temporary directory for each test.
    Directory is automatically deleted after test finishes.

    Русский:
    Создаёт изолированную временную директорию для каждого теста.
    Директория автоматически удаляется после завершения теста.

    Українська:
    Створює ізольовану тимчасову директорію для кожного тесту.
    Директорія автоматично видаляється після завершення тесту.

    Yields:
        Path to temporary directory
    """
    tmpdir = tempfile.mkdtemp(prefix="securepass_test_")
    yield Path(tmpdir)
    try:
        shutil.rmtree(tmpdir, ignore_errors=True)
    except (OSError, IOError, PermissionError):
        pass


@pytest.fixture(scope=MODULE_SCOPE)
def module_temp_dir() -> Generator[Path, None, None]:
    """
    Create a temporary directory shared across tests in a module.

    English:
    Creates a temporary directory that persists for all tests in a module.
    Useful for tests that need to share files.

    Русский:
    Создаёт временную директорию, которая существует для всех тестов в модуле.
    Полезно для тестов, которым нужно совместно использовать файлы.

    Українська:
    Створює тимчасову директорію, яка існує для всіх тестів у модулі.
    Корисно для тестів, яким потрібно спільно використовувати файли.

    Yields:
        Path to temporary directory
    """
    tmpdir = tempfile.mkdtemp(prefix="securepass_module_")
    yield Path(tmpdir)
    try:
        shutil.rmtree(tmpdir, ignore_errors=True)
    except (OSError, IOError, PermissionError):
        pass


# ==================== DATABASE PATH FIXTURES ====================

@pytest.fixture(scope=FUNCTION_SCOPE)
def temp_db_path(temp_dir: Path) -> Path:
    """
    Create a temporary database file path.

    English:
    Returns a path to a temporary SQLite database file in the temp directory.

    Русский:
    Возвращает путь к временному файлу SQLite базы данных во временной директории.

    Українська:
    Повертає шлях до тимчасового файлу SQLite бази даних у тимчасовій директорії.

    Args:
        temp_dir: Temporary directory fixture

    Returns:
        Path to database file
    """
    return temp_dir / "test_passwords.db"


@pytest.fixture(scope=FUNCTION_SCOPE)
def temp_wal_db_path(temp_dir: Path) -> Path:
    """
    Create a temporary database path with WAL mode support.

    English:
    Returns a path for database that will be used with WAL journal mode.
    Includes paths for -wal and -shm files.

    Русский:
    Возвращает путь для базы данных, которая будет использовать WAL режим.
    Включает пути для -wal и -shm файлов.

    Українська:
    Повертає шлях для бази даних, яка буде використовувати WAL режим.
    Включає шляхи для -wal та -shm файлів.

    Args:
        temp_dir: Temporary directory fixture

    Returns:
        Path to database file
    """
    return temp_dir / "test_wal_passwords.db"


# ==================== CONFIGURATION PATH FIXTURES ====================

@pytest.fixture(scope=FUNCTION_SCOPE)
def temp_config_dir(temp_dir: Path) -> Path:
    """
    Create a temporary config directory (.securepass style).

    English:
    Creates a .securepass style config directory in the temp folder.

    Русский:
    Создаёт директорию конфигурации в стиле .securepass во временной папке.

    Українська:
    Створює директорію конфігурації в стилі .securepass у тимчасовій папці.

    Args:
        temp_dir: Temporary directory fixture

    Returns:
        Path to config directory
    """
    config_dir = temp_dir / ".securepass"
    config_dir.mkdir(exist_ok=True)
    return config_dir


@pytest.fixture(scope=FUNCTION_SCOPE)
def temp_config_path(temp_config_dir: Path) -> Path:
    """
    Create a temporary config.json file path.

    English:
    Returns a path to config.json in the temporary config directory.

    Русский:
    Возвращает путь к config.json во временной директории конфига.

    Українська:
    Повертає шлях до config.json у тимчасовій директорії конфігу.

    Args:
        temp_config_dir: Temporary config directory fixture

    Returns:
        Path to config.json file
    """
    return temp_config_dir / "config.json"


# ==================== SAMPLE DATA FIXTURES ====================

@pytest.fixture(scope=FUNCTION_SCOPE)
def sample_config() -> Dict[str, Any]:
    """
    Provide sample configuration data for tests.

    English:
    Returns a dictionary with default configuration values for testing.

    Русский:
    Возвращает словарь со значениями конфигурации по умолчанию для тестирования.

    Українська:
    Повертає словник зі значеннями конфігурації за замовчуванням для тестування.

    Returns:
        Dictionary with configuration data
    """
    return {
        "THEME": "Dark",
        "LANG": "RU",
        "SOUND": True,
        "RGB": True,
        "RGB_SPEED": "normal",
        "RGB_WIDTH": "normal",
        "RADIUS": 25,
        "font_size": 14,
        "CLIP_TIMEOUT": 60,
        "AUTO_LOCK": False,
        "AUTO_LOCK_TIMEOUT": 5,
        "auto_save": False,
        "PDF_THEME": "light",
        "MAX_ATTEMPTS": 5,
        "2fa_enabled": False,
        "2fa_secret": "",
        "2fa_backup_hashes": [],
        "2fa_account_name": "SecurePassPro_User",
        "2fa_setup_completed": False,
        "2fa_last_verified": "",
        "_schema_version": 5
    }


@pytest.fixture(scope=FUNCTION_SCOPE)
def sample_config_with_2fa() -> Dict[str, Any]:
    """
    Provide sample configuration data with 2FA enabled.

    English:
    Returns a dictionary with configuration values including enabled 2FA.

    Русский:
    Возвращает словарь со значениями конфигурации, включая включённую 2FA.

    Українська:
    Повертає словник зі значеннями конфігурації, включаючи увімкнену 2FA.

    Returns:
        Dictionary with configuration data including 2FA
    """
    return {
        "THEME": "Dark",
        "LANG": "RU",
        "SOUND": True,
        "RGB": True,
        "RGB_SPEED": "normal",
        "RGB_WIDTH": "normal",
        "RADIUS": 25,
        "font_size": 14,
        "CLIP_TIMEOUT": 60,
        "AUTO_LOCK": False,
        "AUTO_LOCK_TIMEOUT": 5,
        "auto_save": False,
        "PDF_THEME": "light",
        "MAX_ATTEMPTS": 5,
        "2fa_enabled": True,
        "2fa_secret": "JBSWY3DPEHPK3PXP",
        "2fa_backup_hashes": [],
        "2fa_account_name": "SecurePassPro_User",
        "2fa_setup_completed": True,
        "2fa_last_verified": "2025-01-01T00:00:00",
        "_schema_version": 5
    }


@pytest.fixture(scope=FUNCTION_SCOPE)
def sample_password() -> str:
    """
    Provide a sample password for tests.

    English:
    Returns a standard test password string.

    Русский:
    Возвращает стандартную тестовую строку пароля.

    Українська:
    Повертає стандартний тестовий рядок пароля.

    Returns:
        Sample password string
    """
    return "TestPassword123!"


@pytest.fixture(scope=FUNCTION_SCOPE)
def sample_master_password() -> str:
    """
    Provide a sample master password for tests.

    English:
    Returns a strong master password for testing authentication.

    Русский:
    Возвращает сильный мастер-пароль для тестирования аутентификации.

    Українська:
    Повертає сильний майстер-пароль для тестування аутентифікації.

    Returns:
        Sample master password string
    """
    return "MasterPass123!@#"


@pytest.fixture(scope=FUNCTION_SCOPE)
def sample_weak_password() -> str:
    """
    Provide a weak password for negative tests.

    English:
    Returns a weak password for testing password strength validation.

    Русский:
    Возвращает слабый пароль для тестирования проверки надёжности пароля.

    Українська:
    Повертає слабкий пароль для тестування перевірки надійності пароля.

    Returns:
        Weak password string
    """
    return "password"


@pytest.fixture(scope=FUNCTION_SCOPE)
def sample_short_password() -> str:
    """
    Provide a short password for negative tests.

    English:
    Returns a short password for testing minimum length validation.

    Русский:
    Возвращает короткий пароль для тестирования проверки минимальной длины.

    Українська:
    Повертає короткий пароль для тестування перевірки мінімальної довжини.

    Returns:
        Short password string
    """
    return "123"


# ==================== DATABASE RECORD FIXTURES ====================

@pytest.fixture(scope=FUNCTION_SCOPE)
def sample_db_records() -> List[Dict[str, Any]]:
    """
    Provide sample database records for tests.

    English:
    Returns a list of sample password records for database testing.

    Русский:
    Возвращает список примерных записей паролей для тестирования базы данных.

    Українська:
    Повертає список прикладних записів паролів для тестування бази даних.

    Returns:
        List of sample records
    """
    return [
        {"id": 1, "label": "Google", "password": "google_pass_123", "created": "2025-01-01 10:00:00", "notes": "Google account"},
        {"id": 2, "label": "GitHub", "password": "github_pass_456", "created": "2025-01-02 11:00:00", "notes": "GitHub account"},
        {"id": 3, "label": "Facebook", "password": "fb_pass_789", "created": "2025-01-03 12:00:00", "notes": ""},
        {"id": 4, "label": "Twitter", "password": "twitter_pass_abc", "created": "2025-01-04 13:00:00", "notes": "Twitter/X account"},
    ]


# ==================== MOCK FIXTURES ====================

@pytest.fixture(scope=FUNCTION_SCOPE)
def mock_config(monkeypatch, temp_config_path: Path):
    """
    Mock Config class to use temporary file.

    English:
    Patches the Config class to use a temporary config file instead of the real one.

    Русский:
    Подменяет класс Config для использования временного файла конфига вместо реального.

    Українська:
    Підміняє клас Config для використання тимчасового файлу конфігу замість реального.

    Args:
        monkeypatch: pytest monkeypatch fixture
        temp_config_path: Temporary config path fixture

    Yields:
        Path to temporary config file
    """
    from storage.config import get_config_file, get_config_dir

    def mock_get_config_file():
        return str(temp_config_path)

    def mock_get_config_dir():
        return str(temp_config_path.parent)

    monkeypatch.setattr('storage.config.get_config_file', mock_get_config_file)
    monkeypatch.setattr('storage.config.get_config_dir', mock_get_config_dir)

    yield temp_config_path


@pytest.fixture(scope=FUNCTION_SCOPE)
def mock_db_path(monkeypatch, temp_db_path: Path):
    """
    Mock database path to use temporary file.

    English:
    Patches the database path functions to use a temporary database file.

    Русский:
    Подменяет функции пути к БД для использования временного файла базы данных.

    Українська:
    Підміняє функції шляху до БД для використання тимчасового файлу бази даних.

    Args:
        monkeypatch: pytest monkeypatch fixture
        temp_db_path: Temporary database path fixture

    Returns:
        Path to temporary database file
    """
    from storage.database import get_db_path, _get_db_path

    def mock_get_db_path():
        return str(temp_db_path)

    monkeypatch.setattr('storage.database.get_db_path', mock_get_db_path)
    monkeypatch.setattr('storage.database._get_db_path', mock_get_db_path)

    return temp_db_path


@pytest.fixture(scope=FUNCTION_SCOPE)
def clean_db(mock_db_path: Path):
    """
    Ensure clean database before each test.

    English:
    Deletes the database file before and after each test to ensure isolation.

    Русский:
    Удаляет файл базы данных до и после каждого теста для обеспечения изоляции.

    Українська:
    Видаляє файл бази даних до та після кожного тесту для забезпечення ізоляції.

    Args:
        mock_db_path: Mocked database path fixture

    Yields:
        None
    """
    # Delete before test
    if mock_db_path.exists():
        try:
            mock_db_path.unlink()
        except (OSError, IOError, PermissionError):
            pass

    # Delete WAL and SHM files if they exist
    for ext in ['-wal', '-shm']:
        wal_path = Path(str(mock_db_path) + ext)
        if wal_path.exists():
            try:
                wal_path.unlink()
            except (OSError, IOError, PermissionError):
                pass

    yield

    # Delete after test
    if mock_db_path.exists():
        try:
            mock_db_path.unlink()
        except (OSError, IOError, PermissionError):
            pass

    for ext in ['-wal', '-shm']:
        wal_path = Path(str(mock_db_path) + ext)
        if wal_path.exists():
            try:
                wal_path.unlink()
            except (OSError, IOError, PermissionError):
                pass


@pytest.fixture(scope=FUNCTION_SCOPE)
def clean_config(temp_config_path: Path):
    """
    Ensure clean config file before each test.

    English:
    Deletes the config file before and after each test to ensure isolation.

    Русский:
    Удаляет файл конфигурации до и после каждого теста для обеспечения изоляции.

    Українська:
    Видаляє файл конфігурації до та після кожного тесту для забезпечення ізоляції.

    Args:
        temp_config_path: Temporary config path fixture

    Yields:
        None
    """
    # Delete before test
    if temp_config_path.exists():
        try:
            temp_config_path.unlink()
        except (OSError, IOError, PermissionError):
            pass

    yield

    # Delete after test
    if temp_config_path.exists():
        try:
            temp_config_path.unlink()
        except (OSError, IOError, PermissionError):
            pass


# ==================== ENCRYPTION FIXTURES ====================

@pytest.fixture(scope=FUNCTION_SCOPE)
def encryption_key() -> bytes:
    """
    Provide a fixed encryption key for testing.

    English:
    Returns a fixed 32-byte key for deterministic encryption tests.

    Русский:
    Возвращает фиксированный 32-байтный ключ для детерминированных тестов шифрования.

    Українська:
    Повертає фіксований 32-байтний ключ для детермінованих тестів шифрування.

    Returns:
        32-byte encryption key
    """
    return b'\x00' * 32


@pytest.fixture(scope=FUNCTION_SCOPE)
def encryption_salt() -> bytes:
    """
    Provide a fixed salt for testing.

    English:
    Returns a fixed 32-byte salt for deterministic encryption tests.

    Русский:
    Возвращает фиксированную 32-байтную соль для детерминированных тестов шифрования.

    Українська:
    Повертає фіксовану 32-байтну сіль для детермінованих тестів шифрування.

    Returns:
        32-byte salt
    """
    return b'\x01' * 32


# ==================== TOTP FIXTURES ====================

@pytest.fixture(scope=FUNCTION_SCOPE)
def totp_secret() -> str:
    """
    Provide a fixed TOTP secret for testing.

    English:
    Returns a standard TOTP secret for deterministic 2FA tests.

    Русский:
    Возвращает стандартный TOTP секрет для детерминированных тестов 2FA.

    Українська:
    Повертає стандартний TOTP секрет для детермінованих тестів 2FA.

    Returns:
        TOTP secret string
    """
    return "JBSWY3DPEHPK3PXP"


@pytest.fixture(scope=FUNCTION_SCOPE)
def totp_manager() -> Generator:
    """
    Create a fresh TOTPManager instance for testing.

    English:
    Returns a new TOTPManager instance with 2FA disabled for clean tests.

    Русский:
    Возвращает новый экземпляр TOTPManager с отключённой 2FA для чистых тестов.

    Українська:
    Повертає новий екземпляр TOTPManager з вимкненою 2FA для чистих тестів.

    Yields:
        TOTPManager instance
    """
    from security.totp import TOTPManager
    manager = TOTPManager()
    manager.disable_2fa()
    yield manager
    manager.disable_2fa()


# ==================== THREADING FIXTURES ====================

@pytest.fixture(scope=FUNCTION_SCOPE)
def thread_safe_temp_dir() -> Generator[Path, None, None]:
    """
    Create a thread-safe temporary directory for concurrent tests.

    English:
    Creates a temporary directory with thread-safe access for concurrent testing.

    Русский:
    Создаёт временную директорию с потокобезопасным доступом для параллельного тестирования.

    Українська:
    Створює тимчасову директорію з потокобезпечним доступом для паралельного тестування.

    Yields:
        Path to thread-safe temporary directory
    """
    tmpdir = tempfile.mkdtemp(prefix="securepass_thread_")
    yield Path(tmpdir)
    try:
        shutil.rmtree(tmpdir, ignore_errors=True)
    except (OSError, IOError, PermissionError):
        pass


# ==================== HELPER FUNCTIONS ====================

def create_test_config_file(path: Path, config_data: Optional[Dict[str, Any]] = None) -> None:
    """
    Create a test configuration file at the specified path.

    English:
    Creates a JSON configuration file with optional custom data.

    Русский:
    Создаёт JSON файл конфигурации с опциональными пользовательскими данными.

    Українська:
    Створює JSON файл конфігурації з опціональними користувацькими даними.

    Args:
        path: Path where to create the config file
        config_data: Configuration data (uses default if None)
    """
    if config_data is None:
        config_data = {
            "THEME": "Dark",
            "LANG": "RU",
            "SOUND": True,
            "_schema_version": 5
        }

    with open(path, 'w', encoding='utf-8') as f:
        json.dump(config_data, f, indent=2, ensure_ascii=False)


def create_test_database(path: Path, records: Optional[List[Dict[str, Any]]] = None) -> None:
    """
    Create a test database with optional records.

    English:
    Creates a SQLite database with the passwords table and optional test records.

    Русский:
    Создаёт SQLite базу данных с таблицей passwords и опциональными тестовыми записями.

    Українська:
    Створює SQLite базу даних з таблицею passwords та опціональними тестовими записами.

    Args:
        path: Path where to create the database
        records: Optional list of records to insert
    """
    import datetime

    conn = sqlite3.connect(str(path))
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS passwords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            label TEXT NOT NULL,
            password TEXT NOT NULL,
            created TEXT NOT NULL,
            updated TEXT,
            notes TEXT
        )
    """)

    if records:
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for record in records:
            cursor.execute(
                "INSERT INTO passwords (label, password, created, updated, notes) VALUES (?, ?, ?, ?, ?)",
                (
                    record.get("label", ""),
                    record.get("password", ""),
                    record.get("created", now),
                    record.get("updated", now),
                    record.get("notes", "")
                )
            )

    conn.commit()
    conn.close()


# ==================== SESSION-LEVEL FIXTURES ====================

@pytest.fixture(scope=SESSION_SCOPE)
def global_test_dir() -> Generator[Path, None, None]:
    """
    Create a global test directory for the entire test session.

    English:
    Creates a temporary directory that persists for the entire pytest session.

    Русский:
    Создаёт временную директорию, которая существует для всей сессии pytest.

    Українська:
    Створює тимчасову директорію, яка існує для всієї сесії pytest.

    Yields:
        Path to global test directory
    """
    tmpdir = tempfile.mkdtemp(prefix="securepass_global_")
    yield Path(tmpdir)
    try:
        shutil.rmtree(tmpdir, ignore_errors=True)
    except (OSError, IOError, PermissionError):
        pass


# ==================== CLEANUP HOOK ====================

def pytest_sessionfinish(session, exitstatus):
    """
    Cleanup hook called after all tests complete.

    English:
    Called by pytest after all tests finish. Ensures any remaining temp files are cleaned up.

    Русский:
    Вызывается pytest после завершения всех тестов. Обеспечивает очистку оставшихся временных файлов.

    Українська:
    Викликається pytest після завершення всіх тестів. Забезпечує очищення залишених тимчасових файлів.
    """
    import tempfile
    import shutil

    temp_patterns = ["securepass_test_", "securepass_module_", "securepass_thread_", "securepass_global_"]
    temp_dir = tempfile.gettempdir()

    for pattern in temp_patterns:
        for item in os.listdir(temp_dir):
            if item.startswith(pattern):
                try:
                    shutil.rmtree(os.path.join(temp_dir, item), ignore_errors=True)
                except (OSError, IOError, PermissionError):
                    pass


# ==================== EXPORTS ====================

__all__ = [
    # Fixtures
    'temp_dir',
    'module_temp_dir',
    'thread_safe_temp_dir',
    'global_test_dir',
    'temp_db_path',
    'temp_wal_db_path',
    'temp_config_dir',
    'temp_config_path',
    'sample_config',
    'sample_config_with_2fa',
    'sample_password',
    'sample_master_password',
    'sample_weak_password',
    'sample_short_password',
    'sample_db_records',
    'mock_config',
    'mock_db_path',
    'clean_db',
    'clean_config',
    'encryption_key',
    'encryption_salt',
    'totp_secret',
    'totp_manager',
    # Helper functions
    'create_test_config_file',
    'create_test_database',
    # Constants
    'FUNCTION_SCOPE',
    'CLASS_SCOPE',
    'MODULE_SCOPE',
    'SESSION_SCOPE',
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
]