"""
Password generator and strength calculator with secure memory handling

Генератор паролей и калькулятор стойкости с безопасной работой с памятью
Генератор паролів та калькулятор стійкості з безпечною роботою з пам'яттю

FIXED #M1: Full EFF Diceware word list - now loaded from file
FIXED #EX: Replaced broad Exception with specific exceptions
<<<<<<< HEAD
FIXED: Added full type hints for all methods
"""

=======
"""
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
import secrets
import math
import string
import random
import ctypes
import os
import json
<<<<<<< HEAD
from typing import List, Optional, Tuple, Dict, Any, Union, Set, Callable, cast
=======
from typing import List, Optional, Tuple, Dict, Any, Union
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
from array import array

from utils.logger import get_logger
from utils.secure_memory import SecureBytes, SecurePassword, MemoryGuard, secure_zero_memory, secure_zero_string

logger = get_logger("generator")

# Try to import Argon2 for master password hashing
# Пытаемся импортировать Argon2 для хеширования мастер-пароля
# Намагаємося імпортувати Argon2 для хешування майстер-пароля
<<<<<<< HEAD
_ARGON2_OK: bool = False
=======
_ARGON2_OK = False
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
PasswordHasher = None
VerifyMismatchError = VerificationError = InvalidHashError = Exception

try:
    from argon2 import PasswordHasher
    from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHashError
    _ARGON2_OK = True
except ImportError as e:
    logger.debug(f"Argon2 not available / Argon2 недоступен / Argon2 недоступний: {e}")

# Argon2id parameters for password hashing (OWASP 2024 recommendations)
# Параметры Argon2id для хеширования паролей (рекомендации OWASP 2024)
# Параметри Argon2id для хешування паролів (рекомендації OWASP 2024)
<<<<<<< HEAD
ARGON2_TIME_COST: int = 3
ARGON2_MEMORY_COST: int = 65536
ARGON2_PARALLELISM: int = 4
ARGON2_HASH_LEN: int = 32
=======
ARGON2_TIME_COST = 3
ARGON2_MEMORY_COST = 65536
ARGON2_PARALLELISM = 4
ARGON2_HASH_LEN = 32
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387


# ==================== HELPER FUNCTIONS / ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ / ДОПОМІЖНІ ФУНКЦІЇ ====================

<<<<<<< HEAD
def _secure_zero_bytearray(data: Optional[bytearray]) -> None:
=======
def _secure_zero_bytearray(data: bytearray) -> None:
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
    """Safely zeroes a bytearray

    Безопасно обнуляет bytearray
    Безпечно обнуляє bytearray
    """
    if data is None:
        return
    try:
<<<<<<< HEAD
        length: int = len(data)
=======
        length = len(data)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        ctypes.memset(ctypes.addressof(ctypes.c_char.from_buffer(data)), 0, length)
    except (TypeError, AttributeError, OSError) as e:
        logger.debug(f"Memory zeroing failed / Ошибка обнуления памяти / Помилка обнулення пам'яті: {e}")
        for i in range(len(data)):
            data[i] = 0


def _clear_string(s: str) -> None:
    """Attempts to clear string from memory

    Пытается очистить строку из памяти
    Намагається очистити рядок з пам'яті
    """
    if not s:
        return
    if s.startswith(('[encrypted', 'enc1:', 'enc2:', 'enc3:')):
        return
    try:
<<<<<<< HEAD
        ba: bytearray = bytearray(s.encode('utf-8'))
=======
        ba = bytearray(s.encode('utf-8'))
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        _secure_zero_bytearray(ba)
    except (UnicodeEncodeError, TypeError, MemoryError) as e:
        logger.debug(f"String clearing failed / Ошибка очистки строки / Помилка очищення рядка: {e}")


def secure_compare(a: str, b: str) -> bool:
    """Secure string comparison resistant to timing attacks.

    Безопасное сравнение строк, устойчивое к атакам по времени.
    Безпечне порівняння рядків, стійке до атак за часом.
    """
    return secrets.compare_digest(a.encode('utf-8'), b.encode('utf-8'))


# ==================== SECURE STRING / БЕЗОПАСНАЯ СТРОКА / БЕЗПЕЧНИЙ РЯДОК ====================

class SecureString(SecurePassword):
    """Secure string that is automatically cleared from memory.

    Безопасная строка, автоматически очищаемая из памяти.
    Безпечний рядок, що автоматично очищується з пам'яті.
    """

<<<<<<< HEAD
    def __init__(self, value: Optional[Union[str, bytes, bytearray]] = None) -> None:
=======
    def __init__(self, value: Union[str, bytes, bytearray] = None):
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        super().__init__(value)

    def get(self) -> str:
        """Get string value / Получить строку / Отримати рядок"""
        if self._data is None:
            return ""
        return self._data.decode('utf-8')

    def get_string(self) -> str:
        """Get string value (alias) / Получить строку (алиас) / Отримати рядок (аліас)"""
        return self.get()

    def __str__(self) -> str:
        return self.get()

    def __repr__(self) -> str:
<<<<<<< HEAD
        return f"<SecureString length={len(self)}>"
=======
        return "<SecureString length={}>".format(len(self))
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387


class SecurePasswordContext:
    """Context manager for secure password handling.

    Менеджер контекста для безопасной работы с паролями.
    Менеджер контексту для безпечної роботи з паролями.
    """

<<<<<<< HEAD
    def __init__(self) -> None:
=======
    def __init__(self):
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        self._password: Optional[SecurePassword] = None

    def set_password(self, password: Union[str, SecurePassword]) -> None:
        """Set password / Установить пароль / Встановити пароль"""
        if self._password:
            self._password.clear()
        if isinstance(password, SecurePassword):
            self._password = password
        else:
            self._password = SecurePassword(password)
            _clear_string(password)

    def get(self) -> Optional[str]:
        """Get password as string / Получить пароль как строку / Отримати пароль як рядок"""
        if self._password is None:
            return None
        return self._password.get_string()

    def get_secure(self) -> Optional[SecurePassword]:
        """Get secure password object / Получить безопасный объект пароля / Отримати безпечний об'єкт пароля"""
        return self._password

    def clear(self) -> None:
        """Clear password / Очистить пароль / Очистити пароль"""
        if self._password:
            self._password.clear()
            self._password = None

<<<<<<< HEAD
    def __enter__(self) -> 'SecurePasswordContext':
        return self

    def __exit__(self, exc_type: Optional[type], exc_val: Optional[BaseException], exc_tb: Optional[object]) -> None:
=======
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        self.clear()


# ==================== PASSWORD GENERATOR / ГЕНЕРАТОР ПАРОЛЕЙ / ГЕНЕРАТОР ПАРОЛІВ ====================

class PasswordGenerator:
    """Cryptographically secure password generator with Diceware support

    Криптографически безопасный генератор паролей с поддержкой Diceware
    Криптографічно безпечний генератор паролів з підтримкою Diceware
    """

<<<<<<< HEAD
    DEFAULT_SPECIAL: str = "!@#$%^&*()_+-=[]{}|;:,.<>?/~"
    AMBIGUOUS_CHARS: str = "il1Lo0O"
    UNAMBIGUOUS_CHARS: str = "{}[]()/\\'\"`~,;:.<>"
=======
    DEFAULT_SPECIAL = "!@#$%^&*()_+-=[]{}|;:,.<>?/~"
    AMBIGUOUS_CHARS = "il1Lo0O"
    UNAMBIGUOUS_CHARS = "{}[]()/\\'\"`~,;:.<>"
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

    # FIXED #M1: Full EFF Diceware word list - now loaded from file
    # Полный список слов Diceware EFF - теперь загружается из файла
    # Повний список слів Diceware EFF - тепер завантажується з файлу
    @classmethod
    def _get_diceware_file_paths(cls) -> List[str]:
        """Get possible paths for diceware wordlist file

        Получить возможные пути к файлу со словами Diceware
        Отримати можливі шляхи до файлу зі словами Diceware
        """
<<<<<<< HEAD
        base_dir: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
=======
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

        return [
            os.path.join(base_dir, "resources", "diceware_words.json"),
            os.path.join(base_dir, "data", "diceware_words.json"),
            os.path.join(base_dir, "diceware_words.json"),
            os.path.join(os.path.dirname(__file__), "diceware_words.json"),
            os.path.join(os.getcwd(), "resources", "diceware_words.json"),
            os.path.join(os.getcwd(), "diceware_words.json"),
        ]

    @classmethod
    def _create_default_wordlist(cls) -> List[str]:
        """Create a basic default wordlist when no file is found.

        Создает базовый стандартный список слов, когда файл не найден.
        Створює базовий стандартний список слів, коли файл не знайдено.
        """
        return [
            "abacus", "abdicate", "abduct", "abhor", "abide", "abject", "abjure", "ablate", "ablaze",
            "abnegate", "abode", "abort", "abound", "abrade", "abridge", "abrupt", "absent", "absorb",
            "absurd", "abut", "abysmal", "accent", "accept", "access", "accord", "accost", "accrete",
            "accrue", "accuse", "acerbic", "acetate", "achieve", "acidic", "acme", "acorn", "acquire",
            "acrid", "acumen", "acute", "adage", "adapt", "addict", "addle", "address", "adhere",
            "adieu", "adjacent", "adjure", "adjust", "adman", "admire", "admit", "adobe", "adopt",
            "adore", "adorn", "adrift", "adroit", "adult", "advent", "adverb", "adverse", "advise",
            "advocate", "aegis", "aerate", "aerial", "aerobic", "affable", "affect", "affine", "affirm",
            "affix", "afflict", "affluent", "afford", "affront", "afield", "afire", "afloat", "afoot",
            "afraid", "afresh", "after", "agape", "agate", "agave", "agency", "agenda", "agent",
        ]

    @classmethod
    def _load_diceware_wordlist(cls) -> List[str]:
        """Load full Diceware wordlist from JSON file.

        Загружает полный список слов Diceware из JSON файла.
        Завантажує повний список слів Diceware з JSON файлу.
        """
<<<<<<< HEAD
        possible_paths: List[str] = cls._get_diceware_file_paths()
=======
        possible_paths = cls._get_diceware_file_paths()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

        for path in possible_paths:
            try:
                if os.path.exists(path):
                    with open(path, 'r', encoding='utf-8') as f:
<<<<<<< HEAD
                        data: Union[List[str], Dict[str, Any]] = json.load(f)

                        if isinstance(data, list):
                            wordlist: List[str] = data
                        elif isinstance(data, dict) and 'words' in data:
                            wordlist = cast(List[str], data['words'])
                        elif isinstance(data, dict) and 'diceware' in data:
                            wordlist = cast(List[str], data['diceware'])
=======
                        data = json.load(f)

                        if isinstance(data, list):
                            wordlist = data
                        elif isinstance(data, dict) and 'words' in data:
                            wordlist = data['words']
                        elif isinstance(data, dict) and 'diceware' in data:
                            wordlist = data['diceware']
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
                        else:
                            continue

                        if len(wordlist) >= 7776:
                            logger.info(f"Loaded {len(wordlist)} Diceware words from {path} / Загружено {len(wordlist)} слов Diceware из {path} / Завантажено {len(wordlist)} слів Diceware з {path}")
                            return wordlist
                        elif len(wordlist) >= 1000:
                            logger.info(f"Using partial wordlist from {path} ({len(wordlist)} words) / Используется частичный список из {path} ({len(wordlist)} слов) / Використовується частковий список з {path} ({len(wordlist)} слів)")
                            return wordlist
            except (OSError, IOError, json.JSONDecodeError) as e:
                logger.debug(f"Failed to load diceware words from {path}: {e}")
                continue

        logger.warning("Full Diceware wordlist not found! Using fallback wordlist. / Полный список Diceware не найден! Используется резервный список. / Повний список Diceware не знайдено! Використовується резервний список.")
        return cls._create_default_wordlist()

<<<<<<< HEAD
    def __init__(self) -> None:
        # Main settings / Основные настройки / Основні налаштування
        self.use_upper: bool = True
        self.use_lower: bool = True
        self.use_digits: bool = True
        self.use_special: bool = False
        self.exclude_ambiguous: bool = False
        self.exclude_unambiguous: bool = False
        self.min_each: bool = False
        self.no_repeat: bool = False
        self.length: int = 20

        # Diceware settings / Настройки Diceware / Налаштування Diceware
        self.use_diceware: bool = False
        self.diceware_word_count: int = 4
        self.diceware_separator: str = "-"
        self.diceware_capitalize: bool = False
        self.diceware_add_number: bool = False

        self._diceware_words: Optional[List[str]] = None
        self._wordlist_size: int = 0
        self._secure_buffer: Optional[SecurePassword] = None
=======
    def __init__(self):
        # Main settings / Основные настройки / Основні налаштування
        self.use_upper = True
        self.use_lower = True
        self.use_digits = True
        self.use_special = False
        self.exclude_ambiguous = False
        self.exclude_unambiguous = False
        self.min_each = False
        self.no_repeat = False
        self.length = 20

        # Diceware settings / Настройки Diceware / Налаштування Diceware
        self.use_diceware = False
        self.diceware_word_count = 4
        self.diceware_separator = "-"
        self.diceware_capitalize = False
        self.diceware_add_number = False

        self._diceware_words = None
        self._wordlist_size = 0
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

    @property
    def DICEWARE_WORDS(self) -> List[str]:
        """Lazy-load the Diceware wordlist.

        Ленивая загрузка списка слов Diceware.
        Ліниве завантаження списку слів Diceware.
        """
        if self._diceware_words is None:
            self._diceware_words = self._load_diceware_wordlist()
            self._wordlist_size = len(self._diceware_words)
        return self._diceware_words

    def _get_pool(self) -> str:
        """Get character pool based on current settings

        Получить пул символов на основе текущих настроек
        Отримати пул символів на основі поточних налаштувань
        """
<<<<<<< HEAD
        pool: str = ""
=======
        pool = ""
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        if self.use_lower:
            pool += string.ascii_lowercase
        if self.use_upper:
            pool += string.ascii_uppercase
        if self.use_digits:
            pool += string.digits
        if self.use_special:
            pool += self.DEFAULT_SPECIAL

        if self.exclude_ambiguous:
            for ch in self.AMBIGUOUS_CHARS:
                pool = pool.replace(ch, '')

        if self.exclude_unambiguous:
            for ch in self.UNAMBIGUOUS_CHARS:
                pool = pool.replace(ch, '')

        return pool

    def _get_categories(self) -> List[str]:
        """Get list of character categories for 'min each' mode

        Получить список категорий символов для режима 'минимум из каждой категории'
        Отримати список категорій символів для режиму 'мінімум з кожної категорії'
        """
<<<<<<< HEAD
        categories: List[str] = []
=======
        categories = []
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        if self.use_lower:
            categories.append(string.ascii_lowercase)
        if self.use_upper:
            categories.append(string.ascii_uppercase)
        if self.use_digits:
            categories.append(string.digits)
        if self.use_special:
            categories.append(self.DEFAULT_SPECIAL)

        if self.exclude_ambiguous:
            categories = [''.join(c for c in cat if c not in self.AMBIGUOUS_CHARS) for cat in categories]
        if self.exclude_unambiguous:
            categories = [''.join(c for c in cat if c not in self.UNAMBIGUOUS_CHARS) for cat in categories]

        return [cat for cat in categories if cat]

    def _fix_no_repeats(self, chars: List[str], pool: str) -> Optional[bytearray]:
        """Ensure no consecutive repeated characters, returns bytearray

        Гарантирует отсутствие повторяющихся символов подряд, возвращает bytearray
        Гарантує відсутність повторюваних символів підряд, повертає bytearray
        """
<<<<<<< HEAD
        result: List[str] = list(chars)
        unique_pool: List[str] = list(set(pool))
        max_attempts: int = 300
=======
        result = list(chars)
        unique_pool = list(set(pool))
        max_attempts = 300
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

        if len(pool) < 2 and len(chars) > 1:
            logger.debug("Pool too small for no_repeat mode - disabling / Пул слишком мал для режима no_repeat - отключение / Пул занадто малий для режиму no_repeat - вимкнення")
            return None

<<<<<<< HEAD
        def _secure_shuffle(lst: List[str]) -> None:
            for i in range(len(lst) - 1, 0, -1):
                j: int = secrets.randbelow(i + 1)
=======
        def _secure_shuffle(lst: list) -> None:
            for i in range(len(lst) - 1, 0, -1):
                j = secrets.randbelow(i + 1)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
                lst[i], lst[j] = lst[j], lst[i]

        for _ in range(max_attempts):
            _secure_shuffle(result)
<<<<<<< HEAD
            has_repeat: bool = any(result[i] == result[i + 1] for i in range(len(result) - 1))
=======
            has_repeat = any(result[i] == result[i + 1] for i in range(len(result) - 1))
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            if not has_repeat:
                return bytearray("".join(result), 'utf-8')

        result = list(chars)
        _secure_shuffle(result)
        for attempt in range(max_attempts):
<<<<<<< HEAD
            fixed: bool = False
            for i in range(len(result) - 1):
                if result[i] == result[i + 1]:
                    candidates: List[str] = [c for c in unique_pool if c != result[i] and (i == 0 or c != result[i - 1])]
=======
            fixed = False
            for i in range(len(result) - 1):
                if result[i] == result[i + 1]:
                    candidates = [c for c in unique_pool if c != result[i] and (i == 0 or c != result[i - 1])]
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
                    if candidates:
                        result[i + 1] = secrets.choice(candidates)
                        fixed = True
            if not fixed:
                break
            if not any(result[i] == result[i + 1] for i in range(len(result) - 1)):
                return bytearray("".join(result), 'utf-8')
        return None

    def _generate_diceware_secure(self) -> SecurePassword:
        """Generate Diceware passphrase as SecurePassword

        Генерирует Diceware парольную фразу как SecurePassword
        Генерує Diceware парольну фразу як SecurePassword
        """
<<<<<<< HEAD
        words: List[str] = []
        for _ in range(self.diceware_word_count):
            word: str = secrets.choice(self.DICEWARE_WORDS)
=======
        words = []
        for _ in range(self.diceware_word_count):
            word = secrets.choice(self.DICEWARE_WORDS)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            if self.diceware_capitalize:
                word = word.capitalize()
            words.append(word)

<<<<<<< HEAD
        passphrase: str = self.diceware_separator.join(words)

        if self.diceware_add_number:
            number: str = str(secrets.randbelow(100))
            passphrase += self.diceware_separator + number
            _clear_string(number)

        result: SecurePassword = SecurePassword(passphrase)
=======
        passphrase = self.diceware_separator.join(words)

        if self.diceware_add_number:
            number = str(secrets.randbelow(100))
            passphrase += self.diceware_separator + number
            _clear_string(number)

        result = SecurePassword(passphrase)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

        _clear_string(passphrase)
        for word in words:
            _clear_string(word)

        return result

    def _get_min_required_length(self) -> int:
        """Calculate minimum required length based on active categories

        Вычисляет минимальную длину на основе активных категорий
        Обчислює мінімальну довжину на основі активних категорій
        """
<<<<<<< HEAD
        count: int = 0
=======
        count = 0
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        if self.use_upper:
            count += 1
        if self.use_lower:
            count += 1
        if self.use_digits:
            count += 1
        if self.use_special:
            count += 1

        if self.min_each and count > 0:
            return max(1, count)
        return 1

    def _generate_secure(self) -> Optional[SecurePassword]:
        """Generate a password as SecurePassword based on current settings.

        Генерирует пароль как SecurePassword на основе текущих настроек.
        Генерує пароль як SecurePassword на основі поточних налаштувань.
        """
        if self.use_diceware:
            return self._generate_diceware_secure()

        try:
<<<<<<< HEAD
            length: int = int(self.length)
        except (TypeError, ValueError) as e:
            logger.debug(f"Length conversion error: {e}")
=======
            length = int(self.length)
        except (TypeError, ValueError):
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            return None
        if length <= 0:
            return None

<<<<<<< HEAD
        pool: str = self._get_pool()
        if not pool:
            return None

        min_length: int = self._get_min_required_length()
=======
        pool = self._get_pool()
        if not pool:
            return None

        min_length = self._get_min_required_length()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        if length < min_length:
            return None

        if self.min_each:
<<<<<<< HEAD
            categories: List[str] = self._get_categories()
=======
            categories = self._get_categories()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            if not categories or len(categories) < 1:
                categories = [pool]
            if length < len(categories):
                return None

<<<<<<< HEAD
            password_chars: List[str] = []
=======
            password_chars = []
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            for cat in categories:
                if cat:
                    password_chars.append(secrets.choice(cat))

<<<<<<< HEAD
            remaining: int = length - len(password_chars)
=======
            remaining = length - len(password_chars)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            if remaining > 0 and pool:
                for _ in range(remaining):
                    password_chars.append(secrets.choice(pool))

            for i in range(len(password_chars) - 1, 0, -1):
<<<<<<< HEAD
                j: int = secrets.randbelow(i + 1)
                password_chars[i], password_chars[j] = password_chars[j], password_chars[i]

            result_str: str = "".join(password_chars)
            result: SecurePassword = SecurePassword(result_str)
=======
                j = secrets.randbelow(i + 1)
                password_chars[i], password_chars[j] = password_chars[j], password_chars[i]

            result_str = "".join(password_chars)
            result = SecurePassword(result_str)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            _clear_string(result_str)
        else:
            if not pool:
                return None
            result_str = ''.join(secrets.choice(pool) for _ in range(length))
            result = SecurePassword(result_str)
            _clear_string(result_str)

        if self.no_repeat:
<<<<<<< HEAD
            fixed: Optional[bytearray] = self._fix_no_repeats(list(result.get_string()), pool)
=======
            fixed = self._fix_no_repeats(list(result.get_string()), pool)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            if not fixed:
                return None
            result.clear()
            result = SecurePassword(fixed.decode('utf-8'))
            _secure_zero_bytearray(fixed)

        return result

    def generate(self) -> Optional[str]:
        """
        Generate a password based on current settings.
        CAUTION: Returns a regular Python string.

        Генерирует пароль на основе текущих настроек.
        ВНИМАНИЕ: Возвращает обычную строку Python.

        Генерує пароль на основі поточних налаштувань.
        УВАГА: Повертає звичайний рядок Python.
        """
<<<<<<< HEAD
        secure_pwd: Optional[SecurePassword] = self._generate_secure()
        if secure_pwd is None:
            return None

        result: str = secure_pwd.get_string()
=======
        secure_pwd = self._generate_secure()
        if secure_pwd is None:
            return None

        result = secure_pwd.get_string()
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        secure_pwd.clear()
        return result

    def generate_secure(self) -> Optional[SecurePassword]:
        """Generate a password as SecurePassword.

        Генерирует пароль как SecurePassword.
        Генерує пароль як SecurePassword.
        """
        return self._generate_secure()

    def filter_ambiguous_chars(self, password: str) -> str:
        """Filter out ambiguous characters (0, O, 1, l, I)

        Фильтрует неоднозначные символы (0, O, 1, l, I)
        Фільтрує неоднозначні символи (0, O, 1, l, I)
        """
        if not hasattr(self, '_ambig_trans_table'):
<<<<<<< HEAD
            ambig_map: Dict[str, str] = {
=======
            ambig_map = {
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
                '0': 'O',
                'O': 'Q',
                '1': '!',
                'l': 'L',
                'I': '!',
            }
            self._ambig_trans_table = str.maketrans(ambig_map)

        return password.translate(self._ambig_trans_table)

    def get_entropy_bits(self, password: str) -> float:
        """Calculate entropy bits of a password

        Вычисляет энтропию пароля в битах
        Обчислює ентропію пароля в бітах
        """
        if not password:
            return 0.0

<<<<<<< HEAD
        pool_size: int = 0
=======
        pool_size = 0
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        if any(c.islower() for c in password):
            pool_size += 26
        if any(c.isupper() for c in password):
            pool_size += 26
        if any(c.isdigit() for c in password):
            pool_size += 10
        if any(c in string.punctuation for c in password):
            pool_size += 32

        if pool_size == 0:
            return 0.0

        return len(password) * math.log2(pool_size)

    def clear_sensitive_data(self) -> None:
        """Clear all sensitive data from buffers

        Очищает все чувствительные данные из буферов
        Очищує всі чутливі дані з буферів
        """
        if self._secure_buffer:
            self._secure_buffer.clear()
            self._secure_buffer = None


class StrengthCalculator:
    """
    Calculate password strength metrics

    Вычисляет метрики стойкости пароля
    Обчислює метрики стійкості пароля
    """

    @staticmethod
    def calculate(password: str) -> Dict[str, Any]:
        """
        Calculate password strength
        Returns dict with: pool_size, combinations, entropy_bits, strength_level, crack_time_label

        Вычисляет стойкость пароля
        Возвращает словарь с: pool_size, combinations, entropy_bits, strength_level, crack_time_label

        Обчислює стійкість пароля
        Повертає словник з: pool_size, combinations, entropy_bits, strength_level, crack_time_label
        """
        if not password:
            return {
                'pool_size': 0,
                'combinations': 0,
<<<<<<< HEAD
                'entropy_bits': 0.0,
=======
                'entropy_bits': 0,
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
                'strength_level': 'empty',
                'crack_time_label': ''
            }

<<<<<<< HEAD
        pool_size: int = 0
=======
        pool_size = 0
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        if any(c.islower() for c in password):
            pool_size += 26
        if any(c.isupper() for c in password):
            pool_size += 26
        if any(c.isdigit() for c in password):
            pool_size += 10
        if any(c in string.punctuation for c in password):
            pool_size += 32

        if pool_size == 0:
            pool_size = 1

<<<<<<< HEAD
        entropy_bits: float = len(password) * math.log2(pool_size) if pool_size > 0 else 0.0
        combinations: float = pool_size ** len(password) if pool_size > 0 else 0

        if entropy_bits < 40:
            strength_level: str = 'weak'
            crack_time_label: str = 'time_sec'
=======
        entropy_bits = len(password) * math.log2(pool_size) if pool_size > 0 else 0
        combinations = pool_size ** len(password) if pool_size > 0 else 0

        if entropy_bits < 40:
            strength_level = 'weak'
            crack_time_label = 'time_sec'
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        elif entropy_bits < 60:
            strength_level = 'medium'
            crack_time_label = 'time_day'
        elif entropy_bits < 80:
            strength_level = 'medium'
            crack_time_label = 'time_year'
        else:
            strength_level = 'strong'
            crack_time_label = 'time_cent'

        return {
            'pool_size': pool_size,
            'combinations': f"{combinations:.1e}" if combinations > 0 else "0",
            'entropy_bits': entropy_bits,
            'strength_level': strength_level,
            'crack_time_label': crack_time_label
        }

    @staticmethod
    def calculate_entropy_bits(password: str) -> float:
        """Calculate entropy bits only

        Вычисляет только энтропию в битах
        Обчислює лише ентропію в бітах
        """
        if not password:
            return 0.0

<<<<<<< HEAD
        pool_size: int = 0
=======
        pool_size = 0
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        if any(c.islower() for c in password):
            pool_size += 26
        if any(c.isupper() for c in password):
            pool_size += 26
        if any(c.isdigit() for c in password):
            pool_size += 10
        if any(c in string.punctuation for c in password):
            pool_size += 32

        if pool_size == 0:
            return 0.0

        return len(password) * math.log2(pool_size)


# ==================== ARGON2 HASHING METHODS / МЕТОДЫ ХЕШИРОВАНИЯ ARGON2 / МЕТОДИ ХЕШУВАННЯ ARGON2 ====================

def _hash_argon2(password: str) -> str:
    """Hash password using Argon2id

    Хеширует пароль с использованием Argon2id
    Хешує пароль з використанням Argon2id
    """
    if not _ARGON2_OK:
        raise RuntimeError("Argon2 is not available / Argon2 недоступен / Argon2 недоступний")
    try:
        _ph = PasswordHasher(
            time_cost=ARGON2_TIME_COST,
            memory_cost=ARGON2_MEMORY_COST,
            parallelism=ARGON2_PARALLELISM,
            hash_len=ARGON2_HASH_LEN
        )
        return _ph.hash(password)
    except (ValueError, TypeError, RuntimeError) as e:
        logger.error(f"Argon2 hash error / Ошибка хеширования Argon2 / Помилка хешування Argon2: {e}")
        raise RuntimeError(f"Failed to hash password / Ошибка хеширования пароля / Помилка хешування пароля: {e}")


def _verify_argon2(password: str, stored_hash: str) -> bool:
    """Verify password against Argon2id hash

    Проверяет пароль по хешу Argon2id
    Перевіряє пароль за хешем Argon2id
    """
    try:
        if not _ARGON2_OK:
            return False
        _ph = PasswordHasher(
            time_cost=ARGON2_TIME_COST,
            memory_cost=ARGON2_MEMORY_COST,
            parallelism=ARGON2_PARALLELISM,
            hash_len=ARGON2_HASH_LEN
        )
        _ph.verify(stored_hash, password)
        if _ph.check_needs_rehash(stored_hash):
            logger.debug("Password hash needs rehash / Хеш пароля требует перехеширования / Хеш пароля потребує перехешування")
        return True
    except (VerifyMismatchError, VerificationError, InvalidHashError, TypeError, ValueError) as e:
        logger.debug(f"Argon2 verification failed / Ошибка верификации Argon2 / Помилка верифікації Argon2: {type(e).__name__}")
        return False


# ==================== EXPORTS (FIXED) / ЭКСПОРТЫ (ИСПРАВЛЕНО) / ЕКСПОРТИ (ВИПРАВЛЕНО) ====================
# FIXED: Added StrengthCalculator to __all__ for proper import
# Исправлено: Добавлен StrengthCalculator в __all__ для правильного импорта
# Виправлено: Додано StrengthCalculator в __all__ для правильного імпорту

<<<<<<< HEAD
__all__: List[str] = [
=======
__all__ = [
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
    'SecureString',
    'SecurePasswordContext',
    'PasswordGenerator',
    'StrengthCalculator',
    '_clear_string',
    'secure_compare',
]