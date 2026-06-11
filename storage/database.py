"""
Password database storage with SQLite - Main wrapper module
Обновлён для поддержки новых полей: url, username, email, favorite, category
"""

import os
import sys
import sqlite3
import datetime
import threading
from typing import List, Dict, Any, Optional, Tuple

try:
    from utils.logger import get_logger
except ImportError:
    import logging
    logging.basicConfig(level=logging.WARNING)
    def get_logger(name):
        return logging.getLogger(name)

logger = get_logger("database")

# ==================== IMPORT SPLIT MODULES ====================

from storage.database_queries import (
    DatabaseQueries,
    get_db_path as _get_db_path_queries,
    _get_connection as _get_connection_queries,
    _db_lock,
)

from storage.database_backup import (
    DatabaseBackup,
    DatabaseBackupManager,
    get_backup_manager,
    create_database_backup as _create_backup,
    restore_database_from_backup as _restore_from_backup,
    get_database_backups as _get_backups,
    get_latest_database_backup as _get_latest_backup,
    cleanup_old_database_backups as _cleanup_backups,
    get_database_backup_count as _get_backup_count,
    has_database_backups as _has_backups,
    verify_database_backup as _verify_backup,
    get_backup_directory as _get_backup_dir,
)

from storage.database_migrations import (
    DatabaseMigration,
    SCHEMA_VERSION,
    SCHEMA_VERSION_TABLE,
    init_database_schema,
)

from storage.database_health import (
    DatabaseHealthCheck,
    DatabaseRecovery,
    check_database_health,
    quick_health_check,
    repair_database,
    restore_database_from_backup as _restore_db_from_backup,
    vacuum_database as _vacuum_db,
)


def get_db_path() -> str:
    return _get_db_path_queries()


class PasswordDB:
    """Password database class with CRUD operations for GUI compatibility.
    Extended with new fields: url, username, email, favorite, category.
    """

    _initialized = False

    @classmethod
    def _ensure_initialized(cls) -> None:
        if not cls._initialized:
            init_database_schema()
            cls._initialized = True

    # ==================== CRUD OPERATIONS ====================

    @classmethod
    def save(cls, label: str, password: str, notes: str = "",
             url: str = "", username: str = "", email: str = "",
             category: str = "", favorite: int = 0, lang: str = None) -> int:
        cls._ensure_initialized()
        return DatabaseQueries.save(label, password, notes, url, username, email, category, favorite, lang)

    @classmethod
    def get_all(cls) -> List[Dict[str, Any]]:
        cls._ensure_initialized()
        return DatabaseQueries.get_all()

    @classmethod
    def search(cls, query: str) -> List[Dict[str, Any]]:
        cls._ensure_initialized()
        return DatabaseQueries.search(query)

    @classmethod
    def get_by_id(cls, record_id: int) -> Optional[Dict[str, Any]]:
        cls._ensure_initialized()
        return DatabaseQueries.get_by_id(record_id)

    @classmethod
    def update(cls, record_id: int, label: str, password: Optional[str] = None,
               notes: Optional[str] = None, url: Optional[str] = None,
               username: Optional[str] = None, email: Optional[str] = None,
               category: Optional[str] = None, favorite: Optional[int] = None,
               lang: str = None) -> bool:
        cls._ensure_initialized()
        return DatabaseQueries.update(record_id, label, password, notes, url, username, email, category, favorite, lang)

    @classmethod
    def delete(cls, record_id: int) -> bool:
        cls._ensure_initialized()
        return DatabaseQueries.delete(record_id)

    @classmethod
    def count(cls) -> int:
        cls._ensure_initialized()
        return DatabaseQueries.count()

    @classmethod
    def clear_all(cls) -> bool:
        cls._ensure_initialized()
        return DatabaseQueries.clear_all()

    # ==================== NEW METHODS ====================

    @classmethod
    def toggle_favorite(cls, record_id: int) -> bool:
        cls._ensure_initialized()
        return DatabaseQueries.toggle_favorite(record_id)

    @classmethod
    def get_by_category(cls, category: str) -> List[Dict[str, Any]]:
        cls._ensure_initialized()
        return DatabaseQueries.get_by_category(category)

    @classmethod
    def get_categories(cls) -> List[str]:
        cls._ensure_initialized()
        return DatabaseQueries.get_categories()

    @classmethod
    def get_favorites(cls) -> List[Dict[str, Any]]:
        cls._ensure_initialized()
        return DatabaseQueries.get_favorites()

    @classmethod
    def get_sort_options(cls) -> List[str]:
        cls._ensure_initialized()
        return DatabaseQueries.get_sort_options()

    @classmethod
    def get_sorted(cls, sort_by: str = "favorite_desc") -> List[Dict[str, Any]]:
        cls._ensure_initialized()
        return DatabaseQueries.get_sorted(sort_by)

    # ==================== BACKUP AND RESTORE ====================

    @classmethod
    def create_backup(cls) -> Optional[str]:
        cls._ensure_initialized()
        return _create_backup()

    @classmethod
    def restore_from_backup(cls, backup_path: str = None, target_path: str = None) -> bool:
        cls._ensure_initialized()
        if backup_path is None:
            latest = _get_latest_backup()
            if latest is None:
                logger.warning("No backups available to restore from")
                return False
            backup_path = latest.path
        return _restore_from_backup(backup_path, target_path)

    @classmethod
    def get_backups(cls) -> List[Dict[str, Any]]:
        cls._ensure_initialized()
        return [b.to_dict() for b in _get_backups()]

    @classmethod
    def get_backup_count(cls) -> int:
        cls._ensure_initialized()
        return _get_backup_count()

    @classmethod
    def has_backups(cls) -> bool:
        cls._ensure_initialized()
        return _has_backups()

    @classmethod
    def cleanup_old_backups(cls, keep_count: int = 10, max_age_days: int = 90) -> int:
        cls._ensure_initialized()
        return _cleanup_backups(keep_count, max_age_days)

    @classmethod
    def verify_backup(cls, backup_path: str) -> Tuple[bool, str]:
        cls._ensure_initialized()
        return _verify_backup(backup_path)

    @classmethod
    def get_backup_directory(cls) -> Optional[str]:
        cls._ensure_initialized()
        return _get_backup_dir()

    # ==================== HEALTH CHECK AND MAINTENANCE ====================

    @classmethod
    def vacuum(cls) -> None:
        cls._ensure_initialized()
        _vacuum_db()

    @classmethod
    def health_check(cls) -> Dict[str, Any]:
        cls._ensure_initialized()
        return check_database_health()

    @classmethod
    def quick_health_check(cls) -> Tuple[bool, str]:
        cls._ensure_initialized()
        return quick_health_check()

    @classmethod
    def repair(cls) -> bool:
        cls._ensure_initialized()
        return repair_database()

    @classmethod
    def restore_from_backup_health(cls) -> bool:
        cls._ensure_initialized()
        return _restore_db_from_backup()

    @classmethod
    def checkpoint_wal(cls) -> bool:
        try:
            conn = _get_connection_queries()
            conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            conn.close()
            logger.debug("WAL checkpoint completed")
            return True
        except sqlite3.Error as e:
            logger.error(f"WAL checkpoint failed: {e}")
            return False

    # ==================== CONNECTION MANAGEMENT ====================

    @classmethod
    def close_connection(cls) -> None:
        logger.debug("Database connection closed (no-op for SQLite)")

    @classmethod
    def close_all_connections(cls) -> None:
        logger.debug("All database connections closed")

    # ==================== MIGRATION METHODS ====================

    @classmethod
    def get_schema_version(cls) -> int:
        cls._ensure_initialized()
        db_path = get_db_path()
        return DatabaseMigration.get_current_schema_version(db_path)

    @classmethod
    def migrate_schema(cls, target_version: int = SCHEMA_VERSION) -> bool:
        cls._ensure_initialized()
        db_path = get_db_path()
        return DatabaseMigration.migrate(db_path, target_version)

    # ==================== UTILITY METHODS ====================

    @classmethod
    def get_db_path(cls) -> str:
        return get_db_path()

    @classmethod
    def get_db_size(cls) -> int:
        try:
            db_path = get_db_path()
            if os.path.exists(db_path):
                return os.path.getsize(db_path)
        except (OSError, IOError, PermissionError) as e:
            logger.debug(f"Failed to get DB size: {e}")
        return 0

    @classmethod
    def get_db_size_mb(cls) -> float:
        return cls.get_db_size() / (1024 * 1024)


Database = PasswordDB

# Initialize database schema on module load
_init_lock = threading.Lock()
with _init_lock:
    if not os.environ.get('SECUREPASS_SKIP_DB_INIT', False):
        try:
            init_database_schema()
        except (sqlite3.Error, OSError, IOError, PermissionError) as e:
            logger.error(f"Failed to initialize database on module load: {e}")


__all__ = [
    'PasswordDB',
    'Database',
    'get_db_path',
    'check_database_health',
    'quick_health_check',
    'repair_database',
    'restore_database_from_backup',
    'vacuum_database',
    'SCHEMA_VERSION',
]