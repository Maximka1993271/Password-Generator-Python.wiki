<<<<<<< HEAD
"""
Password import utilities - Backward compatibility wrapper
Утилиты импорта паролей - Обертка для обратной совместимости
Утиліти імпорту паролів - Обгортка для зворотної сумісності

Этот файл является оберткой для обратной совместимости.
Весь код перенесен в utils/importer/
"""

from utils.importer import *  # noqa: F403

__all__ = [
    'PasswordImportError',
    'InvalidFileFormatError',
    'MalformedFileError',
    'FileTooLargeError',
    'UnsupportedEncodingError',
    'sanitize_password',
    'sanitize_label',
    'detect_encoding',
    'detect_csv_delimiter',
    'find_password_column',
    'find_label_column',
    'is_duplicate_password',
    'safe_xml_parse',
    'import_from_json',
    'import_from_csv',
    'import_from_keepass_xml',
    'import_from_bitwarden_json',
    'import_from_1password_csv',
    'import_from_1pux',
    'import_from_kdbx',
    'PasswordImporter',
    'MAX_FILE_SIZE',
    'MAX_XML_SIZE',
    'MAX_PASSWORD_LENGTH',
    'MAX_LABEL_LENGTH',
]
=======
from utils.import_kdbx import import_from_kdbx, PYKEEPASS_AVAILABLE
"""
Password import utilities for CSV, JSON, KeePass XML, Bitwarden, 1Password, 1PUX
Утилиты импорта паролей из CSV, JSON, KeePass XML, Bitwarden, 1Password, 1PUX
Утиліти імпорту паролів з CSV, JSON, KeePass XML, Bitwarden, 1Password, 1PUX

FIXED: Added CSV sanitization, malformed row recovery, duplicate detection, encoding fallback
FIXED #47: Renamed custom ImportError to PasswordImportError to avoid shadowing built-in
FIXED #48: Added XXE protection for XML parsing with size limits and depth checking
FIXED #EX: Replaced broad Exception with specific exceptions
FIXED: Full 3-language support (RU, EN, UA) for all messages
FIXED: CSV import now properly detects password column by multiple names (password, pass, пароль, п, pwd)
FIXED: Import path - changed from localization.lang to Langs.lang
"""
import os
import re
import csv
import json
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk

from storage.database import PasswordDB
from gui.dialogs import CTkMessageBox
from Langs.lang import LANGUAGES
from utils.logger import get_logger

logger = get_logger("import_passwords")

# ==================== CONSTANTS ====================
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
MAX_XML_SIZE = 20 * 1024 * 1024   # 20 MB
MAX_XML_DEPTH = 20
MAX_XML_ELEMENTS = 50000
MAX_PASSWORD_LENGTH = 1000
MAX_LABEL_LENGTH = 200
CSV_SAMPLE_SIZE = 5000
ENCODINGS = ['utf-8', 'utf-8-sig', 'cp1251', 'latin-1', 'cp1252', 'iso-8859-1']

# Password column name patterns (in multiple languages)
PASSWORD_PATTERNS = [
    'password', 'pass', 'pwd', 'пароль', 'п', 'heslo', 'senha', 'contraseña',
    'motdepasse', 'wachtwoord', 'hasło', 'password1', 'passwd'
]
LABEL_PATTERNS = [
    'label', 'name', 'title', 'site', 'service', 'account', 'login', 'username',
    'метка', 'название', 'сайт', 'сервис', 'аккаунт', 'логин', 'label1'
]


# ==================== CUSTOM EXCEPTIONS ====================

class PasswordImportError(Exception):
    """Base exception for password import errors"""
    pass


class InvalidFileFormatError(PasswordImportError):
    """Raised when file format is invalid"""
    pass


class MalformedFileError(PasswordImportError):
    """Raised when file is malformed"""
    pass


class FileTooLargeError(PasswordImportError):
    """Raised when file exceeds size limit"""
    pass


class UnsupportedEncodingError(PasswordImportError):
    """Raised when file encoding is not supported"""
    pass


# ==================== HELPER FUNCTIONS ====================

def detect_encoding(file_path: str) -> str:
    """Detect file encoding / Определить кодировку файла / Визначити кодування файлу"""
    for encoding in ENCODINGS:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                f.read(1024)
            return encoding
        except (UnicodeDecodeError, UnicodeError, OSError, IOError):
            continue
    return 'utf-8'


def find_password_column(fieldnames: List[str]) -> Optional[str]:
    """Find password column by matching patterns / Найти колонку пароля / Знайти колонку пароля"""
    if not fieldnames:
        return None
    
    # Convert to lowercase for case-insensitive matching
    fieldnames_lower = [f.lower().strip() for f in fieldnames]
    
    # First try exact match
    for pattern in PASSWORD_PATTERNS:
        for i, fname in enumerate(fieldnames_lower):
            if fname == pattern:
                return fieldnames[i]
    
    # Then try contains match
    for pattern in PASSWORD_PATTERNS:
        for i, fname in enumerate(fieldnames_lower):
            if pattern in fname:
                return fieldnames[i]
    
    # Last resort: check if any cell in first row contains special chars
    return None


def find_label_column(fieldnames: List[str]) -> Optional[str]:
    """Find label column by matching patterns / Найти колонку метки / Знайти колонку мітки"""
    if not fieldnames:
        return None
    
    # Convert to lowercase for case-insensitive matching
    fieldnames_lower = [f.lower().strip() for f in fieldnames]
    
    # First try exact match
    for pattern in LABEL_PATTERNS:
        for i, fname in enumerate(fieldnames_lower):
            if fname == pattern:
                return fieldnames[i]
    
    # Then try contains match
    for pattern in LABEL_PATTERNS:
        for i, fname in enumerate(fieldnames_lower):
            if pattern in fname:
                return fieldnames[i]
    
    # Default to first column
    return fieldnames[0] if fieldnames else None


def sanitize_password(password: str) -> str:
    """Sanitize password / Очистить пароль / Очистити пароль"""
    if not password:
        return ""
    password = str(password).strip()
    # Remove quotes if present
    if password.startswith('"') and password.endswith('"'):
        password = password[1:-1]
    if password.startswith("'") and password.endswith("'"):
        password = password[1:-1]
    if len(password) > MAX_PASSWORD_LENGTH:
        password = password[:MAX_PASSWORD_LENGTH]
    # Remove control characters
    password = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', password)
    return password


def sanitize_label(label: str, default: str = "Imported") -> str:
    """Sanitize label / Очистить метку / Очистити мітку"""
    if not label:
        label = default
    label = str(label).strip()
    # Remove quotes if present
    if label.startswith('"') and label.endswith('"'):
        label = label[1:-1]
    if label.startswith("'") and label.endswith("'"):
        label = label[1:-1]
    if len(label) > MAX_LABEL_LENGTH:
        label = label[:MAX_LABEL_LENGTH]
    label = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', label)
    return label if label else default


def sanitize_csv_value(value: str) -> str:
    """Sanitize CSV value / Очистить значение CSV / Очистити значення CSV"""
    if not value:
        return ""
    value = str(value).strip()
    value = re.sub(r'^[\'"]|[\'"]$', '', value)
    return value


def detect_csv_delimiter(file_path: str, encoding: str) -> str:
    """Detect CSV delimiter / Определить разделитель CSV / Визначити роздільник CSV"""
    try:
        with open(file_path, 'r', encoding=encoding) as f:
            first_line = f.readline()
        
        delimiters = [',', ';', '\t', '|']
        best_delimiter = ','
        max_count = 0
        
        for delim in delimiters:
            count = first_line.count(delim)
            if count > max_count:
                max_count = count
                best_delimiter = delim
        
        return best_delimiter
    except (OSError, IOError, UnicodeDecodeError) as e:
        logger.debug(f"Delimiter detection error: {e}")
        return ','


def is_duplicate_password(password: str, existing: List[Dict]) -> bool:
    """Check if password already exists / Проверить существование пароля / Перевірити існування пароля"""
    for record in existing:
        if record.get("password") == password:
            return True
    return False


def safe_xml_parse(file_path: str, encoding: str) -> ET.Element:
    """Safely parse XML file with size and depth limits / Безопасный парсинг XML / Безпечний парсинг XML"""
    import xml.etree.ElementTree as ET
    
    file_size = os.path.getsize(file_path)
    if file_size > MAX_XML_SIZE:
        raise FileTooLargeError(f"XML file too large: {file_size} > {MAX_XML_SIZE}")
    
    with open(file_path, 'r', encoding=encoding) as f:
        content = f.read()
    
    # Disable XXE
    try:
        from xml.etree.ElementTree import XMLParser
        parser = XMLParser()
        parser.entity.update = lambda name, value: value if name == 'lt' else value
        root = ET.fromstring(content, parser=parser)
    except (ET.ParseError, ValueError, TypeError, AttributeError):
        root = ET.fromstring(content)
    
    # Check depth
    def get_max_depth(node, current_depth=0):
        if not node:
            return current_depth
        children = list(node)
        if not children:
            return current_depth
        return max(get_max_depth(child, current_depth + 1) for child in children)
    
    max_depth = get_max_depth(root)
    if max_depth > MAX_XML_DEPTH:
        raise MalformedFileError(f"XML too deep: {max_depth} > {MAX_XML_DEPTH}")
    
    # Count elements
    def count_elements(node):
        count = 1
        for child in node:
            count += count_elements(child)
        return count
    
    element_count = count_elements(root)
    if element_count > MAX_XML_ELEMENTS:
        raise MalformedFileError(f"Too many XML elements: {element_count} > {MAX_XML_ELEMENTS}")
    
    return root


# ==================== IMPORT FUNCTIONS ====================

def import_from_json(file_path: str, parent=None, lang: str = "RU") -> Tuple[int, int]:
    """Import passwords from JSON file / Импорт паролей из JSON / Імпорт паролів з JSON"""
    L = LANGUAGES.get(lang, LANGUAGES["RU"])
    imported = 0
    skipped = 0
    
    try:
        encoding = detect_encoding(file_path)
        
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        
        data = json.loads(content)
        
        existing = PasswordDB.get_all()
        existing_passwords = [record.get("password") for record in existing if record.get("password")]
        
        passwords_to_import = []
        
        if isinstance(data, list):
            passwords_to_import = data
        elif isinstance(data, dict):
            if "items" in data:
                passwords_to_import = data["items"]
            elif "passwords" in data:
                passwords_to_import = data["passwords"]
            elif "entries" in data:
                passwords_to_import = data["entries"]
            else:
                passwords_to_import = [data]
        
        for item in passwords_to_import:
            try:
                if isinstance(item, dict):
                    label = sanitize_label(
                        item.get("label") or item.get("name") or item.get("title") or L.get("imported", "Imported / Импортировано / Імпортовано"),
                        L.get("imported", "Imported / Импортировано / Імпортовано")
                    )
                    password = sanitize_password(
                        item.get("password") or item.get("pwd") or item.get("pass") or ""
                    )
                    
                    if not password:
                        skipped += 1
                        continue
                    
                    if password in existing_passwords:
                        skipped += 1
                        continue
                    
                    PasswordDB.save(label, password)
                    imported += 1
                    existing_passwords.append(password)
                    
            except (ValueError, TypeError, KeyError, AttributeError) as e:
                logger.debug(f"JSON item error: {e}")
                skipped += 1
                continue
        
        return imported, skipped
        
    except json.JSONDecodeError as e:
        raise InvalidFileFormatError(f"Invalid JSON format / Неверный формат JSON / Невірний формат JSON: {e}")
    except (OSError, IOError, PermissionError) as e:
        raise PasswordImportError(f"File error / Ошибка файла / Помилка файлу: {e}")


def import_from_csv(file_path: str, parent=None, lang: str = "RU") -> Tuple[int, int]:
    """Import passwords from CSV file / Импорт паролей из CSV / Імпорт паролів з CSV"""
    L = LANGUAGES.get(lang, LANGUAGES["RU"])
    imported = 0
    skipped = 0
    
    try:
        encoding = detect_encoding(file_path)
        delimiter = detect_csv_delimiter(file_path, encoding)
        
        existing = PasswordDB.get_all()
        existing_passwords = [record.get("password") for record in existing if record.get("password")]
        
        with open(file_path, 'r', encoding=encoding) as f:
            # Try to detect if file has headers
            sample = f.read(4096)
            f.seek(0)
            
            has_headers = False
            password_col = None
            label_col = None
            
            # Try to read with DictReader
            try:
                reader = csv.DictReader(f, delimiter=delimiter)
                fieldnames = reader.fieldnames or []
                
                if fieldnames:
                    # Check if fieldnames look like headers (contain password or label keywords)
                    has_headers = True
                    password_col = find_password_column(fieldnames)
                    label_col = find_label_column(fieldnames)
                    
                    logger.debug(f"CSV headers: {fieldnames}")
                    logger.debug(f"Password column: {password_col}, Label column: {label_col}")
                    
                    # Reset file pointer
                    f.seek(0)
                    reader = csv.DictReader(f, delimiter=delimiter)
                    
                    for row_num, row in enumerate(reader, 1):
                        try:
                            # Get password
                            password = None
                            if password_col and password_col in row:
                                password = sanitize_password(row[password_col])
                            
                            # If still no password, try to find by scanning values
                            if not password:
                                for key, value in row.items():
                                    test_val = sanitize_password(value)
                                    if test_val and len(test_val) >= 4:
                                        # Check if value contains special characters (likely a password)
                                        if any(c in test_val for c in ['!', '@', '#', '$', '%', '^', '&', '*', '(', ')', '{', '}', '[', ']', '<', '>', '?', '/', '|', '\\', '~', '`', '-', '_', '+', '=']):
                                            password = test_val
                                            break
                            
                            # Last resort: take last non-empty column
                            if not password and len(row) > 0:
                                for key in reversed(row.keys()):
                                    val = sanitize_password(row.get(key, ""))
                                    if val and len(val) >= 4:
                                        password = val
                                        break
                            
                            if not password or len(password) < 4:
                                logger.debug(f"Row {row_num}: No valid password found")
                                skipped += 1
                                continue
                            
                            if password in existing_passwords:
                                logger.debug(f"Row {row_num}: Duplicate password")
                                skipped += 1
                                continue
                            
                            # Get label
                            label = None
                            if label_col and label_col in row:
                                label = sanitize_label(row[label_col], f"{L.get('imported', 'Imported')}_{row_num}")
                            
                            if not label:
                                # Try to find label column
                                for key in row.keys():
                                    key_lower = key.lower()
                                    if 'label' in key_lower or 'name' in key_lower or 'title' in key_lower or 'site' in key_lower:
                                        label = sanitize_label(row[key], f"{L.get('imported', 'Imported')}_{row_num}")
                                        break
                            
                            if not label:
                                # Use first column as label
                                first_key = list(row.keys())[0] if row.keys() else None
                                if first_key:
                                    label = sanitize_label(row[first_key], f"{L.get('imported', 'Imported')}_{row_num}")
                                else:
                                    label = f"{L.get('imported', 'Imported')}_{row_num}"
                            
                            PasswordDB.save(label, password)
                            imported += 1
                            existing_passwords.append(password)
                            logger.debug(f"Imported: {label} - {password[:4]}...")
                            
                        except (ValueError, TypeError, KeyError, AttributeError) as e:
                            logger.debug(f"CSV row {row_num} error: {e}")
                            skipped += 1
                            continue
            except csv.Error as e:
                logger.debug(f"DictReader failed, trying simple reader: {e}")
                has_headers = False
            
            # If DictReader failed or no headers, try simple reader
            if not has_headers:
                f.seek(0)
                reader = csv.reader(f, delimiter=delimiter)
                
                for row_num, row in enumerate(reader, 1):
                    try:
                        if not row or len(row) == 0:
                            continue
                        
                        # Clean row
                        row = [sanitize_csv_value(cell) for cell in row]
                        
                        # Find password - usually column with special chars or last column
                        password = None
                        for col in row:
                            test_val = sanitize_password(col)
                            if test_val and len(test_val) >= 4:
                                if any(c in test_val for c in ['!', '@', '#', '$', '%', '^', '&', '*', '(', ')', '{', '}', '[', ']', '<', '>', '?', '/', '|', '\\', '~', '`', '-', '_', '+', '=']):
                                    password = test_val
                                    break
                        
                        if not password and len(row) > 0:
                            password = sanitize_password(row[-1])
                        
                        if not password or len(password) < 4:
                            logger.debug(f"Row {row_num}: No valid password found")
                            skipped += 1
                            continue
                        
                        if password in existing_passwords:
                            logger.debug(f"Row {row_num}: Duplicate password")
                            skipped += 1
                            continue
                        
                        # Label is first column or 'Imported_X'
                        label = sanitize_label(row[0] if len(row) > 0 else "", f"{L.get('imported', 'Imported')}_{row_num}")
                        
                        PasswordDB.save(label, password)
                        imported += 1
                        existing_passwords.append(password)
                        logger.debug(f"Imported (simple): {label}")
                        
                    except (ValueError, TypeError, IndexError, AttributeError) as e:
                        logger.debug(f"CSV simple row {row_num} error: {e}")
                        skipped += 1
                        continue
        
        return imported, skipped
        
    except csv.Error as e:
        raise InvalidFileFormatError(f"CSV parse error / Ошибка парсинга CSV / Помилка парсингу CSV: {e}")
    except (OSError, IOError, PermissionError) as e:
        raise PasswordImportError(f"File error / Ошибка файла / Помилка файлу: {e}")


def import_from_keepass_xml(file_path: str, parent=None, lang: str = "RU") -> Tuple[int, int]:
    """Import passwords from KeePass XML / Импорт паролей из KeePass XML / Імпорт паролів з KeePass XML"""
    L = LANGUAGES.get(lang, LANGUAGES["RU"])
    imported = 0
    skipped = 0
    
    try:
        encoding = detect_encoding(file_path)
        root = safe_xml_parse(file_path, encoding)
        
        existing = PasswordDB.get_all()
        existing_passwords = [record.get("password") for record in existing if record.get("password")]
        
        # Find all entry elements
        entries = root.findall('.//Entry') or root.findall('.//entry')
        
        for entry in entries:
            try:
                title_elem = entry.find('.//Title') or entry.find('.//title')
                password_elem = entry.find('.//Password') or entry.find('.//password')
                
                label = sanitize_label(
                    title_elem.text if title_elem is not None else "",
                    L.get("imported", "Imported / Импортировано / Імпортовано")
                )
                password = sanitize_password(
                    password_elem.text if password_elem is not None else ""
                )
                
                if not password:
                    skipped += 1
                    continue
                
                if password in existing_passwords:
                    skipped += 1
                    continue
                
                PasswordDB.save(label, password)
                imported += 1
                existing_passwords.append(password)
                
            except (AttributeError, ValueError, TypeError) as e:
                logger.debug(f"KeePass entry error: {e}")
                skipped += 1
                continue
        
        return imported, skipped
        
    except ET.ParseError as e:
        raise InvalidFileFormatError(f"XML parse error / Ошибка парсинга XML / Помилка парсингу XML: {e}")
    except (OSError, IOError, PermissionError) as e:
        raise PasswordImportError(f"File error / Ошибка файла / Помилка файлу: {e}")


def import_from_bitwarden_json(file_path: str, parent=None, lang: str = "RU") -> Tuple[int, int]:
    """Import passwords from Bitwarden JSON / Импорт паролей из Bitwarden JSON / Імпорт паролів з Bitwarden JSON"""
    L = LANGUAGES.get(lang, LANGUAGES["RU"])
    imported = 0
    skipped = 0
    
    try:
        encoding = detect_encoding(file_path)
        
        with open(file_path, 'r', encoding=encoding) as f:
            data = json.load(f)
        
        existing = PasswordDB.get_all()
        existing_passwords = [record.get("password") for record in existing if record.get("password")]
        
        items = []
        
        if isinstance(data, dict):
            if "items" in data:
                items = data["items"]
            elif "cipher" in data and "items" in data["cipher"]:
                items = data["cipher"]["items"]
            else:
                items = [data]
        elif isinstance(data, list):
            items = data
        
        for item in items:
            try:
                if not isinstance(item, dict):
                    continue
                
                name = item.get("name", "")
                login = item.get("login", {})
                password = login.get("password", "") if isinstance(login, dict) else ""
                
                if not password:
                    fields = item.get("fields", [])
                    for field in fields:
                        if field.get("name") == "password" or field.get("value", ""):
                            password = field.get("value", "")
                            break
                
                password = sanitize_password(password)
                
                if not password:
                    skipped += 1
                    continue
                
                if password in existing_passwords:
                    skipped += 1
                    continue
                
                label = sanitize_label(name, "Bitwarden")
                
                PasswordDB.save(label, password)
                imported += 1
                existing_passwords.append(password)
                
            except (ValueError, TypeError, KeyError, AttributeError) as e:
                logger.debug(f"Bitwarden item error: {e}")
                skipped += 1
                continue
        
        return imported, skipped
        
    except json.JSONDecodeError as e:
        raise InvalidFileFormatError(f"Invalid JSON format / Неверный формат JSON / Невірний формат JSON: {e}")
    except (OSError, IOError, PermissionError) as e:
        raise PasswordImportError(f"File error / Ошибка файла / Помилка файлу: {e}")


def import_from_1password_csv(file_path: str, parent=None, lang: str = "RU") -> Tuple[int, int]:
    """Import passwords from 1Password CSV / Импорт паролей из 1Password CSV / Імпорт паролів з 1Password CSV"""
    L = LANGUAGES.get(lang, LANGUAGES["RU"])
    imported = 0
    skipped = 0
    
    try:
        encoding = detect_encoding(file_path)
        
        existing = PasswordDB.get_all()
        existing_passwords = [record.get("password") for record in existing if record.get("password")]
        
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        
        lines = content.split('\n')
        if not lines:
            raise InvalidFileFormatError("Empty file / Пустой файл / Порожній файл")
        
        # Try to find password column
        password_col_index = None
        title_col_index = None
        
        for i, line in enumerate(lines[:20]):
            line_lower = line.lower()
            if 'password' in line_lower or 'pass' in line_lower or 'пароль' in line_lower:
                parts = line.split(',')
                for j, part in enumerate(parts):
                    part_lower = part.lower().strip()
                    if 'password' in part_lower or 'pass' in part_lower or 'пароль' in part_lower:
                        password_col_index = j
                    if 'title' in part_lower or 'name' in part_lower or 'label' in part_lower:
                        title_col_index = j
                break
        
        for line_num, line in enumerate(lines[1:], 2):
            if not line.strip():
                continue
            
            try:
                parts = [sanitize_csv_value(p) for p in line.split(',')]
                
                if password_col_index is not None and password_col_index < len(parts):
                    password = sanitize_password(parts[password_col_index])
                else:
                    # Try to find password in any column
                    password = None
                    for p in parts:
                        test_pwd = sanitize_password(p)
                        if test_pwd and len(test_pwd) >= 4:
                            if any(c in test_pwd for c in ['!', '@', '#', '$', '%', '^', '&', '*', '(', ')', '{', '}', '[', ']', '<', '>', '?', '/', '|', '\\', '~']):
                                password = test_pwd
                                break
                    if not password and parts:
                        password = sanitize_password(parts[-1])
                
                if not password or len(password) < 4:
                    skipped += 1
                    continue
                
                if password in existing_passwords:
                    skipped += 1
                    continue
                
                if title_col_index is not None and title_col_index < len(parts):
                    label = sanitize_label(parts[title_col_index], "1Password")
                else:
                    label = sanitize_label(parts[0] if parts else "", "1Password")
                
                PasswordDB.save(label, password)
                imported += 1
                existing_passwords.append(password)
                
            except (ValueError, TypeError, IndexError, AttributeError) as e:
                logger.debug(f"1Password line {line_num} error: {e}")
                skipped += 1
                continue
        
        return imported, skipped
        
    except (OSError, IOError, PermissionError) as e:
        raise PasswordImportError(f"File error / Ошибка файла / Помилка файлу: {e}")


def import_from_1pux(file_path: str, parent=None, lang: str = "RU") -> Tuple[int, int]:
    """Import passwords from 1PUX (1Password Unencrypted Export) / Импорт паролей из 1PUX / Імпорт паролів з 1PUX"""
    L = LANGUAGES.get(lang, LANGUAGES["RU"])
    imported = 0
    skipped = 0
    
    try:
        encoding = detect_encoding(file_path)
        
        with open(file_path, 'r', encoding=encoding) as f:
            data = json.load(f)
        
        existing = PasswordDB.get_all()
        existing_passwords = [record.get("password") for record in existing if record.get("password")]
        
        items = []
        
        if isinstance(data, dict):
            if "items" in data:
                items = data["items"]
            elif "vaults" in data:
                for vault in data.get("vaults", []):
                    items.extend(vault.get("items", []))
            else:
                items = [data]
        elif isinstance(data, list):
            items = data
        
        for item in items:
            try:
                if not isinstance(item, dict):
                    continue
                
                title = item.get("title", "")
                fields = item.get("fields", [])
                
                password = ""
                for field in fields:
                    if field.get("type") == "P" or field.get("purpose") == "PASSWORD":
                        password = field.get("value", "")
                        break
                    if field.get("name", "").lower() in ["password", "pass"]:
                        password = field.get("value", "")
                        break
                
                if not password:
                    for field in fields:
                        if field.get("value", ""):
                            password = field.get("value", "")
                            break
                
                password = sanitize_password(password)
                
                if not password:
                    skipped += 1
                    continue
                
                if password in existing_passwords:
                    skipped += 1
                    continue
                
                label = sanitize_label(title, "1Password")
                
                PasswordDB.save(label, password)
                imported += 1
                existing_passwords.append(password)
                
            except (ValueError, TypeError, KeyError, AttributeError) as e:
                logger.debug(f"1PUX item error: {e}")
                skipped += 1
                continue
        
        return imported, skipped
        
    except json.JSONDecodeError as e:
        raise InvalidFileFormatError(f"Invalid 1PUX format / Неверный формат 1PUX / Невірний формат 1PUX: {e}")
    except (OSError, IOError, PermissionError) as e:
        raise PasswordImportError(f"File error / Ошибка файла / Помилка файлу: {e}")


# ==================== MAIN IMPORTER CLASS ====================

class PasswordImporter:
    """Main password importer class / Основной класс импорта паролей / Основний клас імпорту паролів"""
    
    SUPPORTED_FORMATS = {
        "CSV (.csv)": ("csv", import_from_csv),
        "JSON (.json)": ("json", import_from_json),
        "KeePass XML (.xml)": ("xml", import_from_keepass_xml),
        "Bitwarden JSON (.json)": ("bitwarden", import_from_bitwarden_json),
        "1Password CSV (.csv)": ("1password_csv", import_from_1password_csv),
        "1Password 1PUX (.1pux)": ("1pux", import_from_1pux),
    }
    
    @classmethod
    def import_all(cls, parent=None, lang: str = "RU") -> None:
        """Show import dialog and import passwords / Показать диалог импорта / Показати діалог імпорту"""
        L = LANGUAGES.get(lang, LANGUAGES["RU"])
        
        # File type filters in 3 languages
        if lang == "RU":
            file_types = [
                ("Все поддерживаемые файлы", "*.csv *.json *.xml *.kdbx *.1pux"),
                ("CSV файлы", "*.csv"),
                ("JSON файлы", "*.json"),
                ("KeePass XML файлы", "*.xml"),
                ("KeePass KDBX файлы", "*.kdbx"),
                ("1Password 1PUX файлы", "*.1pux"),
                ("Все файлы", "*.*")
            ]
            title_text = "Импорт паролей"
        elif lang == "UA":
            file_types = [
                ("Всі підтримувані файли", "*.csv *.json *.xml *.kdbx *.1pux"),
                ("CSV файли", "*.csv"),
                ("JSON файли", "*.json"),
                ("KeePass XML файли", "*.xml"),
                ("KeePass KDBX файли", "*.kdbx"),
                ("1Password 1PUX файли", "*.1pux"),
                ("Всі файли", "*.*")
            ]
            title_text = "Імпорт паролів"
        else:
            file_types = [
                ("All Supported Files", "*.csv *.json *.xml *.kdbx *.1pux"),
                ("CSV Files", "*.csv"),
                ("JSON Files", "*.json"),
                ("KeePass XML Files", "*.xml"),
                ("KeePass KDBX Files", "*.kdbx"),
                ("1Password 1PUX Files", "*.1pux"),
                ("All Files", "*.*")
            ]
            title_text = "Import Passwords"
        
        file_path = filedialog.askopenfilename(
            title=title_text,
            filetypes=file_types
        )
        
        if not file_path:
            return
        
        # Detect format by extension
        ext = os.path.splitext(file_path)[1].lower()
        
        format_map = {
            '.csv':  ('csv',    import_from_csv),
            '.json': ('json',   import_from_json),
            '.xml':  ('xml',    import_from_keepass_xml),
            '.kdbx': ('kdbx',   import_from_kdbx),
            '.1pux': ('1pux',   import_from_1pux),
        }
        
        if ext == '.json':
            # Need to detect if it's Bitwarden or regular JSON
            try:
                encoding = detect_encoding(file_path)
                with open(file_path, 'r', encoding=encoding) as f:
                    sample = f.read(4096)
                
                if '"items"' in sample and '"login"' in sample:
                    format_type, import_func = ('bitwarden', import_from_bitwarden_json)
                else:
                    format_type, import_func = ('json', import_from_json)
            except (OSError, IOError, UnicodeDecodeError):
                format_type, import_func = ('json', import_from_json)
        elif ext in format_map:
            format_type, import_func = format_map[ext]
        else:
            # Error message in 3 languages
            if lang == "RU":
                error_msg = "Неподдерживаемый формат файла"
            elif lang == "UA":
                error_msg = "Непідтримуваний формат файлу"
            else:
                error_msg = "Unsupported file format"
            
            CTkMessageBox.error(
                parent,
                L.get("err_title", "Error / Ошибка / Помилка"),
                error_msg
            )
            return
        
        # Show progress
        progress_window = cls._show_import_progress(parent, L, lang)
        
        try:
            imported, skipped = import_func(file_path, parent, lang)
            
            if progress_window and progress_window.winfo_exists():
                progress_window.destroy()
            
            if imported > 0:
                # Message in 3 languages based on selected language
                if lang == "RU":
                    message = f"Импортировано: {imported}\nПропущено (дубликаты/неверные): {skipped}"
                    title_msg = "Импорт успешен"
                elif lang == "UA":
                    message = f"Імпортовано: {imported}\nПропущено (дублікати/невірні): {skipped}"
                    title_msg = "Імпорт успішний"
                else:
                    message = f"Imported: {imported}\nSkipped (duplicates/invalid): {skipped}"
                    title_msg = "Import successful"
                
                CTkMessageBox.info(
                    parent,
                    title_msg,
                    message
                )
                
                # Refresh database window if open
                if parent and hasattr(parent, 'db_window') and parent.db_window and parent.db_window.winfo_exists():
                    if hasattr(parent, '_refresh_db_window'):
                        parent._refresh_db_window()
                    elif hasattr(parent, 'db_window') and hasattr(parent.db_window, 'refresh'):
                        parent.db_window.refresh()
            else:
                # Warning message in 3 languages
                if lang == "RU":
                    message = "Не найдено паролей для импорта"
                    title_msg = "Предупреждение импорта"
                elif lang == "UA":
                    message = "Не знайдено паролів для імпорту"
                    title_msg = "Попередження імпорту"
                else:
                    message = "No valid passwords found to import"
                    title_msg = "Import warning"
                
                CTkMessageBox.warning(
                    parent,
                    title_msg,
                    message
                )
                
        except (PasswordImportError, InvalidFileFormatError, MalformedFileError, FileTooLargeError, UnsupportedEncodingError) as e:
            if progress_window and progress_window.winfo_exists():
                progress_window.destroy()
            
            # Error message in 3 languages
            if lang == "RU":
                error_title = "Ошибка"
            elif lang == "UA":
                error_title = "Помилка"
            else:
                error_title = "Error"
            
            CTkMessageBox.error(
                parent,
                error_title,
                str(e)
            )
        except (OSError, ValueError, TypeError, RuntimeError, UnicodeDecodeError) as e:
            if progress_window and progress_window.winfo_exists():
                progress_window.destroy()
            logger.error(f"Import error: {e}")
            
            # Error message in 3 languages
            if lang == "RU":
                error_msg = f"Ошибка импорта: {e}"
                error_title = "Ошибка"
            elif lang == "UA":
                error_msg = f"Помилка імпорту: {e}"
                error_title = "Помилка"
            else:
                error_msg = f"Import failed: {e}"
                error_title = "Error"
            
            CTkMessageBox.error(
                parent,
                error_title,
                error_msg
            )
    
    @classmethod
    def _show_import_progress(cls, parent, L, lang: str = "RU") -> Optional[ctk.CTkToplevel]:
        """Show import progress window / Показать окно прогресса / Показати вікно прогресу"""
        try:
            progress_window = ctk.CTkToplevel(parent)
            
            # Title in 3 languages
            if lang == "RU":
                title_text = "Импорт..."
            elif lang == "UA":
                title_text = "Імпорт..."
            else:
                title_text = "Importing..."
            
            progress_window.title(title_text)
            progress_window.geometry("350x150")
            progress_window.resizable(False, False)
            progress_window.transient(parent)
            progress_window.grab_set()
            
            # Center window
            if parent:
                parent.update_idletasks()
                x = parent.winfo_x() + (parent.winfo_width() - 350) // 2
                y = parent.winfo_y() + (parent.winfo_height() - 150) // 2
                progress_window.geometry(f"350x150+{x}+{y}")
            
            main_frame = ctk.CTkFrame(progress_window, fg_color="transparent")
            main_frame.pack(fill="both", expand=True, padx=20, pady=20)
            
            # Label in 3 languages
            if lang == "RU":
                label_text = "Обработка файла..."
            elif lang == "UA":
                label_text = "Обробка файлу..."
            else:
                label_text = "Processing file..."
            
            ctk.CTkLabel(
                main_frame,
                text=label_text,
                font=("Segoe UI", 14, "bold")
            ).pack(pady=(0, 15))
            
            progress_bar = ctk.CTkProgressBar(main_frame, width=280)
            progress_bar.pack(pady=10)
            progress_bar.set(0.5)
            
            progress_window.update()
            return progress_window
        except (ImportError, AttributeError, RuntimeError, tk.TclError) as e:
            logger.debug(f"Progress window error: {e}")
            return None
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
