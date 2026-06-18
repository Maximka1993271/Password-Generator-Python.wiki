"""
Database CRUD operations.
CRUD операции базы данных.
CRUD операції бази даних.
"""
import os
import sqlite3
import datetime
from typing import List, Dict, Any, Optional

from utils.logger import get_logger
from storage.database_base import (
    _db_lock, get_connection, encrypt_value_for_storage,
    decrypt_value_from_storage, decrypt_record, is_encrypted_value
)

logger = get_logger("database_crud")


def save_password(label: str, password: str, notes: str = "",
                  url: str = "", username: str = "", email: str = "",
                  category: str = "", favorite: int = 0,
                  lang: str = None, custom_fields: str = "[]",
                  tags: str = "[]") -> int:
    """Save password to database."""
    with _db_lock:
        conn = get_connection()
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

            # Trim long fields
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


def get_all_passwords() -> List[Dict[str, Any]]:
    """Get all passwords from database."""
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, label, password, created, updated, notes, 
                       url, username, email, favorite, category, sort_order,
                       custom_fields, password_changed_at, deleted_at, tags
                FROM passwords WHERE deleted_at IS NULL 
                ORDER BY favorite DESC, sort_order ASC, id DESC
            """)
            rows = cursor.fetchall()
            return [decrypt_record(row) for row in rows]
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"Failed to get passwords: {e}")
            return []
        finally:
            conn.close()


def search_passwords(query: str) -> List[Dict[str, Any]]:
    """Search passwords with SQL pre-filtering."""
    query_text = (query or "").casefold()
    if not query_text:
        return get_all_passwords()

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
            return get_all_passwords()
        finally:
            conn.close()

    # Decrypt and filter
    results = []
    for row in candidate_rows:
        record = decrypt_record(row)
        haystack_parts = [
            str(record.get(field, "")) for field in
            ("label", "created", "updated", "notes", "url", "username", "email", "category")
        ]
        
        # Search in tags
        try:
            import json
            tags = json.loads(record.get("tags", "[]") or "[]")
            haystack_parts.extend(str(t) for t in tags)
        except (ValueError, TypeError):
            pass
        
        # Search in custom fields
        try:
            import json
            cf = json.loads(record.get("custom_fields", "[]") or "[]")
            for field in cf:
                haystack_parts.append(str(field.get("name", "")))
                if not field.get("hidden"):
                    haystack_parts.append(str(field.get("value", "")))
        except (ValueError, TypeError):
            pass

        haystack = " ".join(haystack_parts).casefold()
        if query_text in haystack:
            results.append(record)
    
    return results


def get_password_by_id(record_id: int) -> Optional[Dict[str, Any]]:
    """Get password by ID."""
    with _db_lock:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, label, password, created, updated, notes,
                       url, username, email, favorite, category, sort_order,
                       custom_fields, password_changed_at, deleted_at, tags
                FROM passwords WHERE id = ?
            """, (record_id,))
            row = cursor.fetchone()
            return decrypt_record(row) if row else None
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"Failed to get password by ID: {e}")
            return None
        finally:
            conn.close()


def update_password(record_id: int, label: str, password: Optional[str] = None,
                    notes: Optional[str] = None, url: Optional[str] = None,
                    username: Optional[str] = None, email: Optional[str] = None,
                    category: Optional[str] = None, favorite: Optional[int] = None,
                    lang: str = None, custom_fields: Optional[str] = None,
                    tags: Optional[str] = None) -> bool:
    """Update password record."""
    with _db_lock:
        conn = get_connection()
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

            encrypted_label = encrypt_value_for_storage(label, "Label")
            encrypted_password = encrypt_value_for_storage(password, "Password") if password is not None else None
            encrypted_notes = encrypt_value_for_storage(notes, "Notes") if notes is not None else None

            updates = ["label = ?", "updated = ?"]
            params = [encrypted_label, now]

            if encrypted_password is not None:
                # Save current password to history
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
            if custom_fields is not None:
                updates.append("custom_fields = ?")
                params.append(custom_fields)
            if tags is not None:
                updates.append("tags = ?")
                params.append(tags)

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


def delete_password(record_id: int) -> bool:
    """Delete password from database."""
    with _db_lock:
        conn = get_connection()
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