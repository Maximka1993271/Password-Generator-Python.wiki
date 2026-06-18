"""
Database queries module for SecurePassPro - CRUD operations with extended fields
Поддержка новых полей: url, username, email, favorite, category, sort_order
<<<<<<< HEAD

Модуль запросов к базе данных для SecurePassPro - CRUD операции с расширенными полями
Підтримка нових полів: url, username, email, favorite, category, sort_order
=======
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
"""

import os
import sys
import sqlite3
import datetime
import threading
<<<<<<< HEAD
from typing import List, Dict, Any, Optional
=======
from typing import List, Dict, Any, Optional, Tuple
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

try:
    from utils.logger import get_logger
except ImportError:
    import logging
    logging.basicConfig(level=logging.WARNING)
    def get_logger(name):
        return logging.getLogger(name)

logger = get_logger("database_queries")

<<<<<<< HEAD
# ==================== IMPORT FROM DATABASE_BASE ====================
# Use the SAME functions from database_base to avoid duplication
from storage.database_base import (
    get_db_path,
    get_connection,
    _db_lock,
    is_encrypted_value,
    encrypt_value_for_storage,
    decrypt_value_from_storage,
    decrypt_record
)

=======
# ==================== PORTABLE PATHS LOGIC ====================

def _get_base_dir() -> str:
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _get_db_path() -> str:
    base_dir = _get_base_dir()
    securepass_dir = os.path.join(base_dir, ".securepass")
    data_dir = os.path.join(securepass_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    return os.path.join(data_dir, "passwords.db")

def get_db_path() -> str:
    return _get_db_path()

_db_lock = threading.RLock()

def _get_connection() -> sqlite3.Connection:
    db_path = _get_db_path()
    db_dir = os.path.dirname(db_path)
    os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=20.0)
    conn.row_factory = sqlite3.Row
    return conn

# ==================== ENCRYPTION HELPERS ====================

def _is_encrypted_value(value: str) -> bool:
    return isinstance(value, str) and value.startswith(("enc1:", "enc2:", "enc3:"))

def _encrypt_value_for_storage(value: str, field_name: str) -> str:
    if value is None:
        return ""
    if _is_encrypted_value(value):
        return value
    try:
        from security.encryption import encrypt
        return encrypt(str(value))
    except (ValueError, TypeError, MemoryError, RuntimeError, OSError) as e:
        logger.error(f"{field_name} encryption failed: {e}")
        raise

def _decrypt_value_from_storage(value: str, field_name: str) -> str:
    if value is None:
        return ""
    try:
        from security.encryption import decrypt
        return decrypt(str(value))
    except (ValueError, TypeError, UnicodeDecodeError, RuntimeError, OSError) as e:
        logger.error(f"{field_name} decryption failed: {e}")
        return "[decryption failed]"

def _encrypt_password_for_storage(password: str) -> str:
    return _encrypt_value_for_storage(password, "Password")

def _decrypt_password_from_storage(password: str) -> str:
    return _decrypt_value_from_storage(password, "Password")

def _decrypt_record(row: sqlite3.Row) -> Dict[str, Any]:
    record = dict(row)
    record["label"] = _decrypt_value_from_storage(record.get("label", ""), "Label")
    record["password"] = _decrypt_password_from_storage(record.get("password", ""))
    record["notes"] = _decrypt_value_from_storage(record.get("notes", ""), "Notes")
    record["url"] = record.get("url", "") or ""
    record["username"] = record.get("username", "") or ""
    record["email"] = record.get("email", "") or ""
    record["favorite"] = record.get("favorite", 0) or 0
    record["category"] = record.get("category", "") or ""
    record["sort_order"] = record.get("sort_order", 0) or 0
    return record
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

# ==================== CRUD OPERATIONS WITH NEW FIELDS ====================

def _save_password(label: str, password: str, notes: str = "", 
                   url: str = "", username: str = "", email: str = "",
                   category: str = "", favorite: int = 0,
<<<<<<< HEAD
                   lang: str = None, custom_fields: str = "[]",
                   tags: str = "[]") -> int:
    with _db_lock:
        conn = get_connection()
=======
                   lang: str = None) -> int:
    with _db_lock:
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if not label or label.strip() == "":
                if lang:
                    try:
                        from Langs.lang import LANGUAGES
                        label = LANGUAGES.get(lang, LANGUAGES["RU"]).get("db_no_label", "No label")
                    except ImportError:
                        label = "No label"
                else:
                    label = "No label"
            label = str(label)[:200]

            if notes and len(notes) > 500:
                notes = notes[:500]
            if url and len(url) > 500:
                url = url[:500]
            if username and len(username) > 100:
                username = username[:100]
            if email and len(email) > 100:
                email = email[:100]
            if category and len(category) > 100:
                category = category[:100]

<<<<<<< HEAD
            encrypted_label = encrypt_value_for_storage(label, "Label")
            encrypted_password = encrypt_value_for_storage(password, "Password")
            encrypted_notes = encrypt_value_for_storage(notes, "Notes") if notes else ""

            cursor.execute("""
                INSERT INTO passwords 
                (label, password, created, updated, notes, url, username, email,
                 category, favorite, sort_order, custom_fields, password_changed_at, tags) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                encrypted_label, encrypted_password, now, now, encrypted_notes,
                url, username, email, category, favorite, 0,
                custom_fields or "[]",
                now,
                tags or "[]"
=======
            encrypted_label = _encrypt_value_for_storage(label, "Label")
            encrypted_password = _encrypt_password_for_storage(password)
            encrypted_notes = _encrypt_value_for_storage(notes, "Notes") if notes else ""

            cursor.execute("""
                INSERT INTO passwords 
                (label, password, created, updated, notes, url, username, email, category, favorite, sort_order) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                encrypted_label, encrypted_password, now, now, encrypted_notes,
                url, username, email, category, favorite, 0
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            ))
            conn.commit()
            record_id = cursor.lastrowid
            logger.info(f"Password saved with ID: {record_id}")
            return record_id

        except (sqlite3.Error, ValueError, TypeError, OSError, IOError) as e:
            conn.rollback()
            logger.error(f"Failed to save password: {e}")
            raise ValueError(f"Error saving password: {e}")
        finally:
            conn.close()


def _get_all_passwords() -> List[Dict[str, Any]]:
    with _db_lock:
<<<<<<< HEAD
        conn = get_connection()
=======
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, label, password, created, updated, notes, 
<<<<<<< HEAD
                       url, username, email, favorite, category, sort_order,
                       custom_fields, password_changed_at, deleted_at, tags
                FROM passwords WHERE deleted_at IS NULL ORDER BY favorite DESC, sort_order ASC, id DESC
            """)
            rows = cursor.fetchall()
            return [decrypt_record(row) for row in rows]
=======
                       url, username, email, favorite, category, sort_order 
                FROM passwords ORDER BY favorite DESC, sort_order ASC, id DESC
            """)
            rows = cursor.fetchall()
            return [_decrypt_record(row) for row in rows]
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"Failed to get passwords: {e}")
            return []
        finally:
            conn.close()


def _search_passwords(query: str) -> List[Dict[str, Any]]:
<<<<<<< HEAD
    """Search passwords with memory-efficient SQL pre-filtering."""
=======
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
    query_text = (query or "").casefold()
    if not query_text:
        return _get_all_passwords()

<<<<<<< HEAD
    sql_like = f"%{query}%"
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, label, password, created, updated, notes,
                       url, username, email, favorite, category, sort_order,
                       custom_fields, password_changed_at, deleted_at, tags
                FROM passwords
                WHERE deleted_at IS NULL
                  AND (
                    url       LIKE ? COLLATE NOCASE OR
                    username  LIKE ? COLLATE NOCASE OR
                    email     LIKE ? COLLATE NOCASE OR
                    category  LIKE ? COLLATE NOCASE OR
                    created   LIKE ? COLLATE NOCASE OR
                    updated   LIKE ? COLLATE NOCASE OR
                    tags      LIKE ? COLLATE NOCASE OR
                    label     IS NOT NULL OR
                    notes     IS NOT NULL
                  )
                ORDER BY favorite DESC, sort_order ASC, id DESC
            """, (sql_like,) * 7)
            candidate_rows = cursor.fetchall()
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"Search pre-filter failed: {e}")
            return _get_all_passwords()
        finally:
            conn.close()

    # Decrypt candidates and apply full-text match
    results = []
    for row in candidate_rows:
        record = decrypt_record(row)
        haystack_parts = [str(record.get(field, "")) for field in
                          ("label", "created", "updated", "notes",
                           "url", "username", "email", "category")]
        # Also search inside tags JSON array
        try:
            import json as _json
            tags = _json.loads(record.get("tags", "[]") or "[]")
            haystack_parts.extend(str(t) for t in tags)
        except (ValueError, TypeError):
            pass
        # Also search inside custom field names and values
        try:
            import json as _json
            cf = _json.loads(record.get("custom_fields", "[]") or "[]")
            for field in cf:
                haystack_parts.append(str(field.get("name", "")))
                if not field.get("hidden"):
                    haystack_parts.append(str(field.get("value", "")))
        except (ValueError, TypeError):
            pass

        haystack = " ".join(haystack_parts).casefold()
=======
    results = []
    for record in _get_all_passwords():
        haystack = " ".join(str(record.get(field, "")) for field in 
                           ("label", "password", "created", "updated", "notes", 
                            "url", "username", "email", "category")).casefold()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        if query_text in haystack:
            results.append(record)
    return results


def _get_password_by_id(record_id: int) -> Optional[Dict[str, Any]]:
    with _db_lock:
<<<<<<< HEAD
        conn = get_connection()
=======
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, label, password, created, updated, notes,
<<<<<<< HEAD
                       url, username, email, favorite, category, sort_order,
                       custom_fields, password_changed_at, deleted_at, tags
                FROM passwords WHERE id = ?
            """, (record_id,))
            row = cursor.fetchone()
            return decrypt_record(row) if row else None
=======
                       url, username, email, favorite, category, sort_order
                FROM passwords WHERE id = ?
            """, (record_id,))
            row = cursor.fetchone()
            return _decrypt_record(row) if row else None
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"Failed to get password by ID: {e}")
            return None
        finally:
            conn.close()


def _update_password(record_id: int, label: str, password: Optional[str] = None,
                     notes: Optional[str] = None, url: Optional[str] = None,
                     username: Optional[str] = None, email: Optional[str] = None,
                     category: Optional[str] = None, favorite: Optional[int] = None,
<<<<<<< HEAD
                     lang: str = None, custom_fields: Optional[str] = None,
                     tags: Optional[str] = None) -> bool:
    with _db_lock:
        conn = get_connection()
=======
                     lang: str = None) -> bool:
    with _db_lock:
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if not label or label.strip() == "":
                if lang:
                    try:
                        from Langs.lang import LANGUAGES
                        label = LANGUAGES.get(lang, LANGUAGES["RU"]).get("db_no_label", "No label")
                    except ImportError:
                        label = "No label"
                else:
                    label = "No label"
            label = str(label)[:200]

<<<<<<< HEAD
            encrypted_label = encrypt_value_for_storage(label, "Label")
            encrypted_password = encrypt_value_for_storage(password, "Password") if password is not None else None
            encrypted_notes = encrypt_value_for_storage(notes, "Notes") if notes is not None else None
=======
            encrypted_label = _encrypt_value_for_storage(label, "Label")
            encrypted_password = _encrypt_password_for_storage(password) if password is not None else None
            encrypted_notes = _encrypt_value_for_storage(notes, "Notes") if notes is not None else None
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

            updates = ["label = ?", "updated = ?"]
            params = [encrypted_label, now]

            if encrypted_password is not None:
<<<<<<< HEAD
                # Save current password to history before updating
                try:
                    cursor.execute(
                        "SELECT password FROM passwords WHERE id = ?", (record_id,)
                    )
                    old_row = cursor.fetchone()
                    if old_row and old_row[0]:
                        cursor.execute(
                            "INSERT INTO password_history (record_id, password, changed_at) "
                            "VALUES (?, ?, ?)",
                            (record_id, old_row[0], now)
                        )
                except sqlite3.Error as e:
                    logger.debug(f"Password history save error: {e}")

                updates.append("password = ?")
                params.append(encrypted_password)
                updates.append("password_changed_at = ?")
                params.append(now)
=======
                updates.append("password = ?")
                params.append(encrypted_password)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            if encrypted_notes is not None:
                updates.append("notes = ?")
                params.append(encrypted_notes)
            if url is not None:
                updates.append("url = ?")
                params.append(url[:500] if url else "")
            if username is not None:
                updates.append("username = ?")
                params.append(username[:100] if username else "")
            if email is not None:
                updates.append("email = ?")
                params.append(email[:100] if email else "")
            if category is not None:
                updates.append("category = ?")
                params.append(category[:100] if category else "")
            if favorite is not None:
                updates.append("favorite = ?")
                params.append(1 if favorite else 0)
<<<<<<< HEAD
            if custom_fields is not None:
                updates.append("custom_fields = ?")
                params.append(custom_fields)
            if tags is not None:
                updates.append("tags = ?")
                params.append(tags)
=======
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

            params.append(record_id)

            query = f"UPDATE passwords SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)
            conn.commit()
            logger.info(f"Password updated with ID: {record_id}")
            return cursor.rowcount > 0

        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            conn.rollback()
            logger.error(f"Failed to update password: {e}")
            return False
        finally:
            conn.close()


def _delete_password(record_id: int) -> bool:
    with _db_lock:
<<<<<<< HEAD
        conn = get_connection()
=======
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM passwords WHERE id = ?", (record_id,))
            conn.commit()
            logger.info(f"Password deleted with ID: {record_id}")
            return cursor.rowcount > 0
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            conn.rollback()
            logger.error(f"Failed to delete password: {e}")
            return False
        finally:
            conn.close()


def _count_passwords() -> int:
    with _db_lock:
<<<<<<< HEAD
        conn = get_connection()
=======
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM passwords")
            return cursor.fetchone()[0]
        except sqlite3.Error as e:
            logger.error(f"Failed to count passwords: {e}")
            return 0
        finally:
            conn.close()


def _clear_all_passwords() -> bool:
    with _db_lock:
<<<<<<< HEAD
        conn = get_connection()
=======
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM passwords")
            cursor.execute("DELETE FROM sqlite_sequence WHERE name='passwords'")
            conn.commit()
            logger.info("All passwords cleared")
            return True
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Failed to clear passwords: {e}")
            return False
        finally:
            conn.close()


<<<<<<< HEAD
def _soft_delete_password(record_id: int) -> bool:
    """Move record to trash (set deleted_at timestamp)."""
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("UPDATE passwords SET deleted_at = ? WHERE id = ?", (now, record_id))
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Soft delete failed id={record_id}: {e}")
            return False
        finally:
            conn.close()


def _restore_password(record_id: int) -> bool:
    """Restore record from trash (clear deleted_at)."""
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE passwords SET deleted_at = NULL WHERE id = ?", (record_id,))
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Restore failed id={record_id}: {e}")
            return False
        finally:
            conn.close()


def _get_trash() -> list:
    """Return all soft-deleted records ordered by deletion date desc."""
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, label, password, created, updated, notes,
                       url, username, email, favorite, category, sort_order,
                       custom_fields, password_changed_at, deleted_at, tags
                FROM passwords WHERE deleted_at IS NOT NULL ORDER BY deleted_at DESC
            """)
            rows = cursor.fetchall()
            return [decrypt_record(row) for row in rows]
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"Failed to get trash: {e}")
            return []
        finally:
            conn.close()


def _empty_trash() -> int:
    """Permanently delete all trashed records. Returns count deleted."""
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM passwords WHERE deleted_at IS NOT NULL")
            count = cursor.rowcount
            conn.commit()
            return count
        except sqlite3.Error as e:
            conn.rollback()
            logger.error(f"Empty trash failed: {e}")
            return 0
        finally:
            conn.close()


def _pwd_age_days(date_str: str) -> int:
    """Days since date_str (YYYY-MM-DD HH:MM:SS). Returns 0 on any error."""
    if not date_str:
        return 0
    try:
        dt = datetime.datetime.strptime(date_str[:19], "%Y-%m-%d %H:%M:%S")
        return max(0, (datetime.datetime.now() - dt).days)
    except (ValueError, TypeError):
        return 0


def _get_vault_stats() -> dict:
    """Compute vault statistics with minimal memory allocation."""
    import math as _math, string as _str, datetime as _dt

    with _db_lock:
        conn = get_connection()
        try:
            cur = conn.cursor()
            # Counts that need no decryption
            cur.execute("SELECT COUNT(*) FROM passwords WHERE deleted_at IS NULL")
            total = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM passwords WHERE deleted_at IS NOT NULL")
            in_trash = cur.fetchone()[0]
            cur.execute("""
                SELECT COUNT(*) FROM passwords
                WHERE deleted_at IS NULL AND (url IS NULL OR TRIM(url) = '')
            """)
            no_url = cur.fetchone()[0]
            ninety_days_ago = (
                _dt.datetime.now() - _dt.timedelta(days=90)
            ).strftime("%Y-%m-%d %H:%M:%S")
            cur.execute("""
                SELECT COUNT(*) FROM passwords
                WHERE deleted_at IS NULL
                  AND (password_changed_at IS NULL
                       OR password_changed_at < ?)
            """, (ninety_days_ago,))
            old_pwd = cur.fetchone()[0]
            cur.execute("""
                SELECT COUNT(*) FROM passwords
                WHERE deleted_at IS NULL
                  AND tags IS NOT NULL AND tags != '[]' AND tags != ''
            """)
            with_tags = cur.fetchone()[0]

            if total == 0:
                return {"total": 0, "weak": 0, "duplicates": 0,
                        "no_url": no_url, "old_pwd": old_pwd,
                        "in_trash": in_trash, "with_tags": with_tags}

            # For weak/duplicate we must decrypt passwords
            cur.execute("""
                SELECT password FROM passwords WHERE deleted_at IS NULL
            """)
            enc_pwds = [row[0] for row in cur.fetchall()]
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"Vault stats query failed: {e}")
            return {"total": 0, "weak": 0, "duplicates": 0,
                    "no_url": 0, "old_pwd": 0, "in_trash": 0, "with_tags": 0}
        finally:
            conn.close()

    def _is_weak(pwd):
        if not pwd:
            return True
        pool = 0
        if any(c.islower() for c in pwd): pool += 26
        if any(c.isupper() for c in pwd): pool += 26
        if any(c.isdigit() for c in pwd): pool += 10
        if any(c in _str.punctuation for c in pwd): pool += 32
        pool = pool or 1
        return len(pwd) * _math.log2(pool) < 40

    plain_pwds = [decrypt_value_from_storage(p, "Password") for p in enc_pwds]
    weak = sum(1 for p in plain_pwds if _is_weak(p))
    duplicates = total - len(set(plain_pwds))
    # Cleanup
    for i in range(len(plain_pwds)):
        plain_pwds[i] = ""
    del plain_pwds

    return {"total": total, "weak": weak, "duplicates": duplicates,
            "no_url": no_url, "old_pwd": old_pwd, "in_trash": in_trash,
            "with_tags": with_tags}


def _toggle_favorite(record_id: int) -> bool:
    with _db_lock:
        conn = get_connection()
=======
def _toggle_favorite(record_id: int) -> bool:
    with _db_lock:
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT favorite FROM passwords WHERE id = ?", (record_id,))
            row = cursor.fetchone()
            if row is None:
                return False
            new_favorite = 0 if row[0] else 1
            cursor.execute("UPDATE passwords SET favorite = ?, updated = ? WHERE id = ?",
                          (new_favorite, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), record_id))
            conn.commit()
            logger.info(f"Toggled favorite for ID {record_id} to {new_favorite}")
            return True
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            conn.rollback()
            logger.error(f"Failed to toggle favorite: {e}")
            return False
        finally:
            conn.close()


def _get_by_category(category: str) -> List[Dict[str, Any]]:
    with _db_lock:
<<<<<<< HEAD
        conn = get_connection()
=======
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, label, password, created, updated, notes,
<<<<<<< HEAD
                       url, username, email, favorite, category, sort_order,
                       custom_fields, password_changed_at, deleted_at, tags
                FROM passwords WHERE category = ? AND deleted_at IS NULL ORDER BY favorite DESC, sort_order ASC
            """, (category,))
            rows = cursor.fetchall()
            return [decrypt_record(row) for row in rows]
=======
                       url, username, email, favorite, category, sort_order
                FROM passwords WHERE category = ? ORDER BY favorite DESC, sort_order ASC
            """, (category,))
            rows = cursor.fetchall()
            return [_decrypt_record(row) for row in rows]
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"Failed to get passwords by category: {e}")
            return []
        finally:
            conn.close()


def _get_categories() -> List[str]:
    with _db_lock:
<<<<<<< HEAD
        conn = get_connection()
=======
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT category FROM passwords WHERE category != '' ORDER BY category")
            rows = cursor.fetchall()
            return [row[0] for row in rows]
        except sqlite3.Error as e:
            logger.error(f"Failed to get categories: {e}")
            return []
        finally:
            conn.close()


def _get_favorites() -> List[Dict[str, Any]]:
    with _db_lock:
<<<<<<< HEAD
        conn = get_connection()
=======
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, label, password, created, updated, notes,
<<<<<<< HEAD
                       url, username, email, favorite, category, sort_order,
                       custom_fields, password_changed_at, deleted_at, tags
                FROM passwords WHERE favorite = 1 AND deleted_at IS NULL ORDER BY sort_order ASC, id DESC
            """)
            rows = cursor.fetchall()
            return [decrypt_record(row) for row in rows]
=======
                       url, username, email, favorite, category, sort_order
                FROM passwords WHERE favorite = 1 ORDER BY sort_order ASC, id DESC
            """)
            rows = cursor.fetchall()
            return [_decrypt_record(row) for row in rows]
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"Failed to get favorites: {e}")
            return []
        finally:
            conn.close()


def _get_sort_options() -> List[str]:
    """Get available sort options for UI"""
    return ["favorite_desc", "date_desc", "date_asc", "label_asc", "label_desc", "category_asc"]


def _get_passwords_sorted(sort_by: str = "favorite_desc") -> List[Dict[str, Any]]:
    with _db_lock:
<<<<<<< HEAD
        conn = get_connection()
=======
        conn = _get_connection()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        try:
            cursor = conn.cursor()
            
            sort_map = {
<<<<<<< HEAD
                "favorite_desc":   "ORDER BY favorite DESC, sort_order ASC, id DESC",
                "date_desc":       "ORDER BY created DESC",
                "date_asc":        "ORDER BY created ASC",
                "label_asc":       "ORDER BY label ASC",
                "label_desc":      "ORDER BY label DESC",
                "category_asc":    "ORDER BY category ASC, label ASC",
                "fav_alpha":       "ORDER BY favorite DESC, label ASC",
                "updated_desc":    "ORDER BY updated DESC",
                "pwd_age_asc":     "ORDER BY password_changed_at ASC",
=======
                "favorite_desc": "ORDER BY favorite DESC, sort_order ASC, id DESC",
                "date_desc": "ORDER BY created DESC",
                "date_asc": "ORDER BY created ASC",
                "label_asc": "ORDER BY label ASC",
                "label_desc": "ORDER BY label DESC",
                "category_asc": "ORDER BY category ASC, label ASC",
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            }
            
            order_by = sort_map.get(sort_by, "ORDER BY favorite DESC, sort_order ASC, id DESC")
            
            cursor.execute(f"""
                SELECT id, label, password, created, updated, notes,
<<<<<<< HEAD
                       url, username, email, favorite, category, sort_order,
                       custom_fields, password_changed_at, deleted_at, tags
                FROM passwords WHERE deleted_at IS NULL {order_by}
            """)
            rows = cursor.fetchall()
            return [decrypt_record(row) for row in rows]
=======
                       url, username, email, favorite, category, sort_order
                FROM passwords {order_by}
            """)
            rows = cursor.fetchall()
            return [_decrypt_record(row) for row in rows]
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"Failed to get sorted passwords: {e}")
            return []
        finally:
            conn.close()


# ==================== CRUD OPERATIONS CLASS ====================

class DatabaseQueries:
    """Database CRUD operations class with extended fields support."""

    @staticmethod
    def save(label: str, password: str, notes: str = "",
             url: str = "", username: str = "", email: str = "",
<<<<<<< HEAD
             category: str = "", favorite: int = 0, lang: str = None,
             custom_fields: str = "[]", tags: str = "[]") -> int:
        return _save_password(label, password, notes, url, username, email, category, favorite, lang, custom_fields, tags)
=======
             category: str = "", favorite: int = 0, lang: str = None) -> int:
        return _save_password(label, password, notes, url, username, email, category, favorite, lang)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

    @staticmethod
    def get_all() -> List[Dict[str, Any]]:
        return _get_all_passwords()

    @staticmethod
    def search(query: str) -> List[Dict[str, Any]]:
        return _search_passwords(query)

    @staticmethod
    def get_by_id(record_id: int) -> Optional[Dict[str, Any]]:
        return _get_password_by_id(record_id)

    @staticmethod
    def update(record_id: int, label: str, password: Optional[str] = None,
               notes: Optional[str] = None, url: Optional[str] = None,
               username: Optional[str] = None, email: Optional[str] = None,
               category: Optional[str] = None, favorite: Optional[int] = None,
<<<<<<< HEAD
               lang: str = None, custom_fields: Optional[str] = None,
               tags: Optional[str] = None) -> bool:
        return _update_password(record_id, label, password, notes, url, username, email, category, favorite, lang, custom_fields, tags)

    @staticmethod
    def soft_delete(record_id: int) -> bool:
        return _soft_delete_password(record_id)

    @staticmethod
    def restore(record_id: int) -> bool:
        return _restore_password(record_id)

    @staticmethod
    def get_trash() -> list:
        return _get_trash()

    @staticmethod
    def empty_trash() -> int:
        return _empty_trash()

    @staticmethod
    def get_stats() -> dict:
        return _get_vault_stats()
=======
               lang: str = None) -> bool:
        return _update_password(record_id, label, password, notes, url, username, email, category, favorite, lang)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

    @staticmethod
    def delete(record_id: int) -> bool:
        return _delete_password(record_id)

    @staticmethod
    def count() -> int:
        return _count_passwords()

    @staticmethod
    def clear_all() -> bool:
        return _clear_all_passwords()

    # ==================== NEW METHODS ====================
    
    @staticmethod
    def toggle_favorite(record_id: int) -> bool:
        return _toggle_favorite(record_id)

    @staticmethod
    def get_by_category(category: str) -> List[Dict[str, Any]]:
        return _get_by_category(category)

    @staticmethod
    def get_categories() -> List[str]:
        return _get_categories()

    @staticmethod
    def get_favorites() -> List[Dict[str, Any]]:
        return _get_favorites()

    @staticmethod
    def get_sort_options() -> List[str]:
        return _get_sort_options()

    @staticmethod
    def get_sorted(sort_by: str = "favorite_desc") -> List[Dict[str, Any]]:
        return _get_passwords_sorted(sort_by)


__all__ = [
    'DatabaseQueries',
    'get_db_path',
    '_get_connection',
    '_db_lock',
]