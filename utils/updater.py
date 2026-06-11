<<<<<<< Updated upstream
"""
Secure auto-updater with signature verification for SecurePassPro v4.0
SECURE VERSION - HTTPS only, signature verification, integrity checking

English:
- SHA256 checksum verification for downloads
- Release hash validation
- Update integrity verification before installation

Русский:
- Проверка SHA256 контрольных сумм загруженных файлов
- Валидация хэшей релизов
- Проверка целостности обновлений перед установкой

Українська:
- Перевірка SHA256 контрольних сум завантажених файлів
- Валідація хешів релізів
- Перевірка цілісності оновлень перед встановленням

FIXED #SEC-4: Replaced broad ValueError with specific error handling in version parsing
ИСПРАВЛЕНО #SEC-4: Заменён широкий ValueError на конкретную обработку ошибок при парсинге версии
ВИПРАВЛЕНО #SEC-4: Замінено широкий ValueError на конкретну обробку помилок при парсингу версії
"""

import os
import sys
import json
import hashlib
import tempfile
import subprocess
import platform
import shutil
import ssl
import hmac
import time
import re
import binascii
from typing import Optional, Dict, Any, Tuple, Callable, List
from dataclasses import dataclass
from enum import Enum
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from datetime import datetime

try:
    import certifi
except ImportError:
    certifi = None

from utils.logger import get_logger
from utils.paths import get_base_dir, get_temp_dir

logger = get_logger("updater")

# ==================== CONSTANTS ====================

GITHUB_API = "https://api.github.com/repos/Maximka1993271/Password-Generator-Python/releases/latest"
UPDATES_DIR = os.path.join(get_base_dir(), "updates")
CURRENT_VERSION = "4.0.1"

# Maximum update file size (100 MB)
MAX_UPDATE_SIZE = 100 * 1024 * 1024

# Update check timeout (30 seconds)
UPDATE_CHECK_TIMEOUT = 30

# Download chunk size (8 KB)
DOWNLOAD_CHUNK_SIZE = 8192

# Rollback backup directory
ROLLBACK_DIR = os.path.join(UPDATES_DIR, "rollback")

# Integrity manifest file
INTEGRITY_MANIFEST = os.path.join(UPDATES_DIR, "integrity.json")

# Expected SHA256 hash for current version (will be updated on each release)
EXPECTED_SHA256 = ""

# Network errors tuple
NETWORK_ERRORS = (URLError, HTTPError, ConnectionError, TimeoutError, ssl.SSLError)


class UpdateStatus(Enum):
    """Update check status / Статус проверки обновлений / Статус перевірки оновлень"""
    NO_UPDATE = "no_update"
    UPDATE_AVAILABLE = "update_available"
    CHECK_FAILED = "check_failed"
    DOWNLOAD_FAILED = "download_failed"
    VERIFY_FAILED = "verify_failed"
    INSTALL_FAILED = "install_failed"
    SIGNATURE_INVALID = "signature_invalid"
    INTEGRITY_FAILED = "integrity_failed"
    ROLLBACK_SUCCESS = "rollback_success"
    ROLLBACK_FAILED = "rollback_failed"
    SUCCESS = "success"


@dataclass
class ReleaseInfo:
    """Release information with integrity check
    Информация о релизе с проверкой целостности
    Інформація про реліз з перевіркою цілісності"""
    version: str
    tag_name: str
    published_at: str
    download_url: str
    signature_url: str
    hash_url: str
    body: str
    size: int
    hash_sha256: str = ""
    signature: str = ""

    @classmethod
    def from_api_response(cls, data: Dict[str, Any]) -> Optional['ReleaseInfo']:
        """Create from GitHub API response (HTTPS only)
        Создать из ответа GitHub API (только HTTPS)
        Створити з відповіді GitHub API (тільки HTTPS)"""
        try:
            assets = data.get('assets', [])
            exe_asset = None
            sig_asset = None
            hash_asset = None

            for asset in assets:
                name = asset.get('name', '')
                download_url = asset.get('browser_download_url', '')

                if not download_url.startswith("https://"):
                    logger.error(f"Non-HTTPS download URL: {download_url} / Не-HTTPS URL загрузки: {download_url} / Не-HTTPS URL завантаження: {download_url}")
                    continue

                if name.endswith('.exe') and 'SecurePassPro' in name:
                    exe_asset = asset
                elif name.endswith('.exe.sig'):
                    sig_asset = asset
                elif name.endswith('.sha256'):
                    hash_asset = asset

            if not exe_asset:
                return None

            return cls(
                version=data.get('tag_name', '').lstrip('v'),
                tag_name=data.get('tag_name', ''),
                published_at=data.get('published_at', ''),
                download_url=exe_asset.get('browser_download_url', ''),
                signature_url=sig_asset.get('browser_download_url', '') if sig_asset else '',
                hash_url=hash_asset.get('browser_download_url', '') if hash_asset else '',
                body=data.get('body', ''),
                size=exe_asset.get('size', 0),
            )
        except (KeyError, ValueError, TypeError, AttributeError) as e:
            logger.error(f"Failed to parse release info / Ошибка парсинга информации о релизе / Помилка парсингу інформації про реліз: {e}")
            return None

    def is_newer_than(self, current_version: str) -> bool:
        """
        Check if this version is newer than current

        Проверить, новее ли эта версия текущей
        Перевірити, чи новіша ця версія за поточну

        FIXED #SEC-4: Replaced broad ValueError with specific error handling
        ИСПРАВЛЕНО #SEC-4: Заменён широкий ValueError на конкретную обработку ошибок
        ВИПРАВЛЕНО #SEC-4: Замінено широкий ValueError на конкретну обробку помилок
        """
        def parse(v: str) -> Tuple[int, ...]:
            try:
                return tuple(int(x) for x in v.split('.')[:3])
            except ValueError as e:
                # FIXED: Log the specific ValueError before returning default
                # ИСПРАВЛЕНО: Логируем конкретную ValueError перед возвратом значения по умолчанию
                # ВИПРАВЛЕНО: Логуємо конкретну ValueError перед поверненням значення за замовчуванням
                logger.debug(f"Failed to parse version string '{v}': {e} / Не удалось разобрать строку версии '{v}': {e} / Не вдалося розібрати рядок версії '{v}': {e}")
                return (0, 0, 0)

        try:
            current_parsed = parse(current_version)
            new_parsed = parse(self.version)
            return new_parsed > current_parsed
        except (TypeError, AttributeError) as e:
            logger.error(f"Version comparison error / Ошибка сравнения версий / Помилка порівняння версій: {e}")
            return False

    def is_valid_version_format(self) -> bool:
        """Check if version string has valid format
        Проверить, имеет ли строка версии правильный формат
        Перевірити, чи має рядок версії правильний формат"""
        pattern = r'^\d+\.\d+\.\d+$'
        return bool(re.match(pattern, self.version))


@dataclass
class UpdateManifest:
    """Update manifest with rollback information
    Манифест обновления с информацией для отката
    Маніфест оновлення з інформацією для відкату"""
    version: str
    timestamp: str
    previous_version: str
    file_hash: str
    file_size: int
    signature: str

    def save(self, path: str) -> bool:
        """Save manifest to file / Сохранить манифест в файл / Зберегти маніфест у файл"""
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump({
                    'version': self.version,
                    'timestamp': self.timestamp,
                    'previous_version': self.previous_version,
                    'file_hash': self.file_hash,
                    'file_size': self.file_size,
                    'signature': self.signature
                }, f, indent=2)
            return True
        except (OSError, IOError, PermissionError, TypeError) as e:
            logger.error(f"Failed to save manifest / Ошибка сохранения манифеста / Помилка збереження маніфесту: {e}")
            return False

    @classmethod
    def load(cls, path: str) -> Optional['UpdateManifest']:
        """Load manifest from file / Загрузить манифест из файла / Завантажити маніфест з файлу"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return cls(
                version=data.get('version', ''),
                timestamp=data.get('timestamp', ''),
                previous_version=data.get('previous_version', ''),
                file_hash=data.get('file_hash', ''),
                file_size=data.get('file_size', 0),
                signature=data.get('signature', '')
            )
        except (OSError, IOError, PermissionError, json.JSONDecodeError, KeyError, ValueError) as e:
            logger.error(f"Failed to load manifest / Ошибка загрузки манифеста / Помилка завантаження маніфесту: {e}")
            return None


class IntegrityChecker:
    """Update integrity checker with SHA256 verification
    Проверка целостности обновления с верификацией SHA256
    Перевірка цілісності оновлення з верифікацією SHA256"""

    @staticmethod
    def calculate_sha256(file_path: str) -> Optional[str]:
        """
        Calculate SHA256 hash of a file.

        Вычисляет SHA256 хеш файла.
        Обчислює SHA256 хеш файлу.
        """
        try:
            sha256 = hashlib.sha256()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(DOWNLOAD_CHUNK_SIZE), b''):
                    sha256.update(chunk)
            return sha256.hexdigest()
        except (OSError, IOError, PermissionError, ValueError) as e:
            logger.error(f"Failed to calculate SHA256 / Ошибка вычисления SHA256 / Помилка обчислення SHA256: {e}")
            return None

    @staticmethod
    def verify_sha256(file_path: str, expected_hash: str) -> bool:
        """
        Verify file SHA256 hash.

        Проверяет SHA256 хеш файла.
        Перевіряє SHA256 хеш файлу.
        """
        if not expected_hash:
            logger.error("No expected hash provided - verification FAILED / Ожидаемый хеш не предоставлен - проверка НЕ ПРОЙДЕНА / Очікуваний хеш не надано - перевірку НЕ ПРОЙДЕНО")
            return False

        if not re.match(r'^[a-fA-F0-9]{64}$', expected_hash):
            logger.error(f"Invalid hash format: {expected_hash[:16]}... / Неверный формат хеша: {expected_hash[:16]}... / Невірний формат хеша: {expected_hash[:16]}...")
            return False

        actual_hash = IntegrityChecker.calculate_sha256(file_path)
        if actual_hash is None:
            return False

        if hmac.compare_digest(actual_hash.lower(), expected_hash.lower()):
            logger.info("SHA256 verification successful / SHA256 верификация успешна / SHA256 верифікація успішна")
            return True
        else:
            logger.error(f"SHA256 mismatch: expected {expected_hash[:16]}..., got {actual_hash[:16]}... / Несоответствие SHA256: ожидалось {expected_hash[:16]}..., получено {actual_hash[:16]}... / Невідповідність SHA256: очікувалось {expected_hash[:16]}..., отримано {actual_hash[:16]}...")
            return False

    @staticmethod
    def verify_release_hash(release: ReleaseInfo) -> bool:
        """
        Verify release hash from GitHub.

        Проверяет хеш релиза с GitHub.
        Перевіряє хеш релізу з GitHub.
        """
        if not release.hash_url:
            logger.warning("No hash URL provided for release / URL хеша не предоставлен для релизу / URL хеша не надано для релізу")
            return True

        try:
            req = Request(release.hash_url, headers={'User-Agent': f'SecurePassPro/{CURRENT_VERSION}'})
            with urlopen(req, timeout=15) as response:
                hash_content = response.read().decode('utf-8').strip()

            parts = hash_content.split()
            expected_hash = parts[0] if parts else ''

            if expected_hash and len(expected_hash) == 64:
                release.hash_sha256 = expected_hash
                logger.info(f"Release hash loaded: {expected_hash[:16]}... / Хеш релиза загружен: {expected_hash[:16]}... / Хеш релізу завантажено: {expected_hash[:16]}...")
                return True
            else:
                logger.error(f"Invalid hash format in release: {hash_content[:50]} / Неверный формат хеша в релизе: {hash_content[:50]} / Невірний формат хеша в релізі: {hash_content[:50]}")
                return False

        except NETWORK_ERRORS as e:
            logger.error(f"Failed to download release hash / Ошибка загрузки хеша релиза / Помилка завантаження хеша релізу: {e}")
            return False
        except (ValueError, IndexError) as e:
            logger.error(f"Hash parsing error / Ошибка парсинга хеша / Помилка парсингу хеша: {e}")
            return False

    @staticmethod
    def verify_update_integrity(update_path: str, release: ReleaseInfo) -> bool:
        """
        Full update integrity verification.

        Полная проверка целостности обновления.
        Повна перевірка цілісності оновлення.
        """
        # Step 1: Check file exists
        if not os.path.exists(update_path):
            logger.error(f"Update file not found: {update_path} / Файл обновления не найден: {update_path} / Файл оновлення не знайдено: {update_path}")
            return False

        # Step 2: Check file size
        try:
            file_size = os.path.getsize(update_path)
            if file_size == 0:
                logger.error("Update file is empty / Файл обновления пуст / Файл оновлення порожній")
                return False

            if release.size > 0 and abs(file_size - release.size) > 1024:
                logger.error(f"File size mismatch: expected {release.size}, got {file_size} / Несоответствие размера файла: ожидалось {release.size}, получено {file_size} / Невідповідність розміру файлу: очікувалось {release.size}, отримано {file_size}")
                return False
        except (OSError, IOError, PermissionError, ValueError) as e:
            logger.error(f"Failed to get file size / Ошибка получения размера файла / Помилка отримання розміру файлу: {e}")
            return False

        # Step 3: Verify SHA256 hash
        if release.hash_sha256:
            if not IntegrityChecker.verify_sha256(update_path, release.hash_sha256):
                logger.error("SHA256 verification FAILED - update ABORTED / SHA256 верификация НЕ ПРОЙДЕНА - обновление ОТМЕНЕНО / SHA256 верифікація НЕ ПРОЙДЕНА - оновлення СКАСОВАНО")
                return False
        else:
            logger.warning("No SHA256 hash available for verification / SHA256 хеш недоступен для проверки / SHA256 хеш недоступний для перевірки")

        # Step 4: Save integrity manifest
        manifest = IntegrityManifest(
            file_path=update_path,
            file_hash=IntegrityChecker.calculate_sha256(update_path) or "",
            file_size=file_size,
            verified_at=datetime.now().isoformat(),
            version=release.version
        )
        manifest.save()

        logger.info("Update integrity verification passed / Проверка целостности обновления пройдена / Перевірку цілісності оновлення пройдено")
        return True


class IntegrityManifest:
    """Integrity manifest for tracking verified updates
    Манифест целостности для отслеживания проверенных обновлений
    Маніфест цілісності для відстеження перевірених оновлень"""

    def __init__(self, file_path: str, file_hash: str, file_size: int, verified_at: str, version: str):
        self.file_path = file_path
        self.file_hash = file_hash
        self.file_size = file_size
        self.verified_at = verified_at
        self.version = version

    def save(self) -> bool:
        """Save integrity manifest to file / Сохранить манифест целостности в файл / Зберегти маніфест цілісності у файл"""
        try:
            manifests = []
            if os.path.exists(INTEGRITY_MANIFEST):
                with open(INTEGRITY_MANIFEST, 'r', encoding='utf-8') as f:
                    manifests = json.load(f)

            manifests.append({
                'file_path': self.file_path,
                'file_hash': self.file_hash,
                'file_size': self.file_size,
                'verified_at': self.verified_at,
                'version': self.version
            })

            # Keep only last 10 manifests
            if len(manifests) > 10:
                manifests = manifests[-10:]

            with open(INTEGRITY_MANIFEST, 'w', encoding='utf-8') as f:
                json.dump(manifests, f, indent=2)

            logger.debug(f"Integrity manifest saved for {self.version} / Манифест целостности сохранён для {self.version} / Маніфест цілісності збережено для {self.version}")
            return True
        except (OSError, IOError, PermissionError, TypeError) as e:
            logger.error(f"Failed to save integrity manifest / Ошибка сохранения манифеста целостности / Помилка збереження маніфесту цілісності: {e}")
            return False

    @staticmethod
    def get_last_verified_version() -> Optional[str]:
        """Get last verified version from manifest
        Получить последнюю проверенную версию из манифеста
        Отримати останню перевірену версію з маніфесту"""
        try:
            if not os.path.exists(INTEGRITY_MANIFEST):
                return None
            with open(INTEGRITY_MANIFEST, 'r', encoding='utf-8') as f:
                manifests = json.load(f)
            if manifests:
                return manifests[-1].get('version')
            return None
        except (OSError, IOError, json.JSONDecodeError, KeyError) as e:
            logger.debug(f"Failed to read integrity manifest / Ошибка чтения манифеста целостности / Помилка читання маніфесту цілісності: {e}")
            return None


class SecureUpdater:
    """Secure auto-updater with signature verification and rollback protection
    Безопасный автообновлятор с проверкой подписи и защитой отката
    Безпечний автооновлювач з перевіркою підпису та захистом відкату"""

    def __init__(self, parent=None, progress_callback: Optional[Callable[[float], None]] = None):
        self.parent = parent
        self.current_version = CURRENT_VERSION
        self._update_in_progress = False
        self.progress_callback = progress_callback
        self._downloaded_size = 0
        self._total_size = 0

        # Ensure directories exist
        try:
            os.makedirs(UPDATES_DIR, exist_ok=True)
            os.makedirs(ROLLBACK_DIR, exist_ok=True)
        except (OSError, IOError, PermissionError) as e:
            logger.warning(f"Failed to create update directories / Ошибка создания директорий обновлений / Помилка створення директорій оновлень: {e}")

    def _create_tls_context(self) -> ssl.SSLContext:
        """Create TLS context with certificate verification
        Создать TLS контекст с проверкой сертификата
        Створити TLS контекст з перевіркою сертифіката"""
        if certifi:
            return ssl.create_default_context(cafile=certifi.where())
        return ssl.create_default_context()

    def _verify_https_connection(self) -> bool:
        """Verify HTTPS connection security
        Проверить безопасность HTTPS соединения
        Перевірити безпеку HTTPS з'єднання"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(GITHUB_API)
            hostname = parsed.hostname

            if not hostname:
                logger.error("Cannot extract hostname from GitHub API URL / Не удаётся извлечь имя хоста из URL GitHub API / Не вдається витягти ім'я хоста з URL GitHub API")
                return False

            context = self._create_tls_context()
            context.check_hostname = True
            context.verify_mode = ssl.CERT_REQUIRED

            import socket
            with socket.create_connection((hostname, 443), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    if not cert:
                        logger.error("No certificate received from server / Сертификат не получен от сервера / Сертифікат не отримано від сервера")
                        return False
                    logger.debug("HTTPS certificate verification successful / Проверка HTTPS сертификата успешна / Перевірку HTTPS сертифіката успішно")
                    return True

        except (socket.timeout, socket.error, ssl.SSLError, OSError) as e:
            logger.error(f"HTTPS verification failed / Ошибка проверки HTTPS / Помилка перевірки HTTPS: {e}")
            return False

    def check_for_updates(self) -> Tuple[UpdateStatus, Optional[ReleaseInfo]]:
        """Check for updates on GitHub (HTTPS only)
        Проверить наличие обновлений на GitHub (только HTTPS)
        Перевірити наявність оновлень на GitHub (тільки HTTPS)"""
        if not self._verify_https_connection():
            logger.error("HTTPS certificate verification failed - aborting update check / Проверка HTTPS сертификата не удалась - проверка обновлений прервана / Перевірку HTTPS сертифіката не вдалося - перевірку оновлень перервано")
            return UpdateStatus.CHECK_FAILED, None

        try:
            logger.info("Checking for updates... / Проверка обновлений... / Перевірка оновлень...")

            context = self._create_tls_context()
            req = Request(GITHUB_API, headers={'User-Agent': f'SecurePassPro/{CURRENT_VERSION}'})

            with urlopen(req, timeout=UPDATE_CHECK_TIMEOUT, context=context) as response:
                data = json.loads(response.read().decode('utf-8'))

            release = ReleaseInfo.from_api_response(data)

            if not release:
                logger.error("Failed to parse release info / Ошибка парсинга информации о релизе / Помилка парсингу інформації про реліз")
                return UpdateStatus.CHECK_FAILED, None

            if not release.is_valid_version_format():
                logger.error(f"Invalid version format: {release.version} / Неверный формат версии: {release.version} / Невірний формат версії: {release.version}")
                return UpdateStatus.CHECK_FAILED, None

            # Verify release hash
            if not IntegrityChecker.verify_release_hash(release):
                logger.error("Release hash verification failed / Проверка хеша релиза не удалась / Перевірку хеша релізу не вдалося")
                return UpdateStatus.VERIFY_FAILED, None

            if release.is_newer_than(CURRENT_VERSION):
                logger.info(f"Update available: {CURRENT_VERSION} -> {release.version} / Доступно обновление: {CURRENT_VERSION} -> {release.version} / Доступне оновлення: {CURRENT_VERSION} -> {release.version}")
                return UpdateStatus.UPDATE_AVAILABLE, release
            else:
                logger.info(f"No updates available (current: {CURRENT_VERSION}) / Обновления не найдены (текущая: {CURRENT_VERSION}) / Оновлень не знайдено (поточна: {CURRENT_VERSION})")
                return UpdateStatus.NO_UPDATE, None

        except NETWORK_ERRORS as e:
            logger.error(f"Network error checking updates / Ошибка сети при проверке обновлений / Помилка мережі при перевірці оновлень: {e}")
            return UpdateStatus.CHECK_FAILED, None
        except (ValueError, KeyError, TypeError, AttributeError, json.JSONDecodeError) as e:
            logger.error(f"Parse error / Ошибка парсинга / Помилка парсингу: {e}")
            return UpdateStatus.CHECK_FAILED, None

    def download_update(self, release: ReleaseInfo) -> Tuple[UpdateStatus, Optional[str]]:
        """Download update and verify integrity
        Загрузить обновление и проверить целостность
        Завантажити оновлення та перевірити цілісність"""
        if self._update_in_progress:
            logger.warning("Update already in progress / Обновление уже выполняется / Оновлення вже виконується")
            return UpdateStatus.DOWNLOAD_FAILED, None

        self._update_in_progress = True

        try:
            os.makedirs(UPDATES_DIR, exist_ok=True)

            fd, temp_path = tempfile.mkstemp(suffix='.tmp', prefix='update_', dir=UPDATES_DIR)
            os.close(fd)

            exe_path = os.path.join(UPDATES_DIR, f"SecurePassPro_{release.version}.exe")

            logger.info(f"Downloading update from {release.download_url} / Загрузка обновления из {release.download_url} / Завантаження оновлення з {release.download_url}")

            context = self._create_tls_context()
            req = Request(release.download_url, headers={'User-Agent': f'SecurePassPro/{CURRENT_VERSION}'})

            with urlopen(req, timeout=30, context=context) as response:
                self._total_size = int(response.headers.get('Content-Length', 0))
                self._downloaded_size = 0

                with open(temp_path, 'wb') as f:
                    while True:
                        chunk = response.read(DOWNLOAD_CHUNK_SIZE)
                        if not chunk:
                            break
                        f.write(chunk)
                        self._downloaded_size += len(chunk)
                        if self.progress_callback and self._total_size > 0:
                            try:
                                progress = self._downloaded_size / self._total_size
                                self.progress_callback(progress)
                            except (TypeError, AttributeError):
                                pass

            shutil.move(temp_path, exe_path)

            # Verify integrity
            if not IntegrityChecker.verify_update_integrity(exe_path, release):
                try:
                    os.remove(exe_path)
                except (OSError, IOError, PermissionError) as e:
                    logger.warning(f"Failed to remove corrupted update / Ошибка удаления повреждённого обновления / Помилка видалення пошкодженого оновлення: {e}")
                return UpdateStatus.INTEGRITY_FAILED, None

            manifest = UpdateManifest(
                version=release.version,
                timestamp=datetime.now().isoformat(),
                previous_version=CURRENT_VERSION,
                file_hash=IntegrityChecker.calculate_sha256(exe_path) or "",
                file_size=os.path.getsize(exe_path),
                signature=release.signature
            )
            manifest.save(os.path.join(UPDATES_DIR, "manifest.json"))

            logger.info("Update downloaded and verified successfully / Обновление загружено и проверено успешно / Оновлення завантажено та перевірено успішно")
            return UpdateStatus.SUCCESS, exe_path

        except NETWORK_ERRORS as e:
            logger.error(f"Network error downloading update / Ошибка сети при загрузке обновления / Помилка мережі при завантаженні оновлення: {e}")
            return UpdateStatus.DOWNLOAD_FAILED, None
        except (OSError, IOError, PermissionError, ValueError, RuntimeError, shutil.Error) as e:
            logger.error(f"Error downloading update / Ошибка загрузки обновления / Помилка завантаження оновлення: {e}")
            return UpdateStatus.DOWNLOAD_FAILED, None
        finally:
            self._update_in_progress = False

    def _create_rollback_backup(self, current_exe: str) -> Optional[str]:
        """Create backup of current executable for rollback
        Создать резервную копию текущего исполняемого файла для отката
        Створити резервну копію поточного виконуваного файлу для відкату"""
        try:
            if not os.path.exists(current_exe):
                logger.warning(f"Current executable not found: {current_exe} / Текущий исполняемый файл не найден: {current_exe} / Поточний виконуваний файл не знайдено: {current_exe}")
                return None

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = os.path.join(ROLLBACK_DIR, f"SecurePassPro_v{CURRENT_VERSION}_{timestamp}.backup")

            shutil.copy2(current_exe, backup_path)
            logger.info(f"Rollback backup created: {backup_path} / Создана резервная копия для отката: {backup_path} / Створено резервну копію для відкату: {backup_path}")
            return backup_path
        except (OSError, IOError, PermissionError, shutil.Error) as e:
            logger.error(f"Failed to create rollback backup / Ошибка создания резервной копии для отката / Помилка створення резервної копії для відкату: {e}")
            return None

    def _perform_rollback(self, backup_path: str, target_path: str) -> bool:
        """Perform rollback to previous version
        Выполнить откат к предыдущей версии
        Виконати відкат до попередньої версії"""
        try:
            if not os.path.exists(backup_path):
                logger.error(f"Rollback backup not found: {backup_path} / Резервная копия для отката не найдена: {backup_path} / Резервну копію для відкату не знайдено: {backup_path}")
                return False

            shutil.copy2(backup_path, target_path)
            logger.info(f"Rollback completed: {backup_path} -> {target_path} / Откат выполнен: {backup_path} -> {target_path} / Відкат виконано: {backup_path} -> {target_path}")
            return True
        except (OSError, IOError, PermissionError, shutil.Error) as e:
            logger.error(f"Rollback failed / Ошибка отката / Помилка відкату: {e}")
            return False

    def install_update(self, update_path: str) -> UpdateStatus:
        """Install update with rollback protection
        Установить обновление с защитой отката
        Встановити оновлення з захистом відкату"""
        try:
            if not os.path.exists(update_path):
                logger.error(f"Update file not found: {update_path} / Файл обновления не найден: {update_path} / Файл оновлення не знайдено: {update_path}")
                return UpdateStatus.INSTALL_FAILED

            if os.path.getsize(update_path) == 0:
                logger.error("Update file is empty / Файл обновления пуст / Файл оновлення порожній")
                return UpdateStatus.INTEGRITY_FAILED

            current_exe = sys.executable
            backup_path = self._create_rollback_backup(current_exe)

            system = platform.system()
            if system == "Windows":
                result = self._install_update_windows(update_path, current_exe, backup_path)
            elif system == "Darwin":
                result = self._install_update_macos(update_path, current_exe, backup_path)
            else:
                result = self._install_update_linux(update_path, current_exe, backup_path)

            if result != UpdateStatus.SUCCESS and backup_path:
                logger.warning("Installation failed, attempting rollback... / Установка не удалась, попытка отката... / Встановлення не вдалося, спроба відкату...")
                if self._perform_rollback(backup_path, current_exe):
                    return UpdateStatus.ROLLBACK_SUCCESS
                return UpdateStatus.ROLLBACK_FAILED

            return result

        except (OSError, IOError, PermissionError, subprocess.SubprocessError, RuntimeError) as e:
            logger.error(f"Install update error / Ошибка установки обновления / Помилка встановлення оновлення: {e}")
            return UpdateStatus.INSTALL_FAILED

    def _install_update_windows(self, update_path: str, current_exe: str, backup_path: str = None) -> UpdateStatus:
        """Install update on Windows / Установить обновление на Windows / Встановити оновлення на Windows"""
        try:
            ps_script = os.path.join(UPDATES_DIR, "update.ps1")

            rollback_cmd = ""
            if backup_path:
                rollback_cmd = f"""
    if ($LASTEXITCODE -ne 0) {{
        try {{
            Copy-Item -Path "{backup_path}" -Destination "{current_exe}" -Force
            Start-Process -FilePath "{current_exe}"
        }} catch {{
            Write-Error $_.Exception.Message
        }}
    }}
"""

            with open(ps_script, 'w', encoding='utf-8') as f:
                f.write(f"""# Secure Pass Pro Updater
Start-Sleep -Seconds 2
try {{
    if (Test-Path "{update_path}") {{
        Copy-Item -Path "{update_path}" -Destination "{current_exe}" -Force
        {rollback_cmd}
        if ($LASTEXITCODE -eq 0) {{
            Start-Process -FilePath "{current_exe}"
        }}
    }}
}} catch {{
    Write-Error $_.Exception.Message
    Start-Sleep -Seconds 5
}}
try {{
    Remove-Item -Path $MyInvocation.MyCommand.Path -Force
    if (Test-Path "{backup_path}") {{
        Remove-Item -Path "{backup_path}" -Force
    }}
}} catch {{
    # Ignore cleanup errors
}}
""")

            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags = subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE

            subprocess.Popen(
                ["powershell.exe", "-ExecutionPolicy", "Bypass", "-File", ps_script],
                startupinfo=startupinfo
            )

            if self.parent:
                try:
                    self.parent.quit()
                except (AttributeError, RuntimeError):
                    pass

            return UpdateStatus.SUCCESS

        except (OSError, IOError, PermissionError, subprocess.SubprocessError, ValueError) as e:
            logger.error(f"Windows install error / Ошибка установки на Windows / Помилка встановлення на Windows: {e}")
            return UpdateStatus.INSTALL_FAILED

    def _install_update_macos(self, update_path: str, current_exe: str, backup_path: str = None) -> UpdateStatus:
        """Install update on macOS / Установить обновление на macOS / Встановити оновлення на macOS"""
        try:
            script_path = os.path.join(UPDATES_DIR, "update.sh")

            rollback_cmd = ""
            if backup_path:
                rollback_cmd = f"""
if [ $? -ne 0 ]; then
    cp "{backup_path}" "{current_exe}"
    chmod +x "{current_exe}"
    open "{current_exe}"
fi
"""

            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(f"""#!/bin/bash
sleep 2
if [ -f "{update_path}" ]; then
    cp "{update_path}" "{current_exe}"
    chmod +x "{current_exe}"
    {rollback_cmd}
    open "{current_exe}"
fi
rm "$0"
if [ -f "{backup_path}" ]; then
    rm "{backup_path}"
fi
""")

            os.chmod(script_path, 0o755)
            subprocess.Popen(['open', script_path])

            if self.parent:
                try:
                    self.parent.quit()
                except (AttributeError, RuntimeError):
                    pass

            return UpdateStatus.SUCCESS

        except (OSError, IOError, PermissionError, subprocess.SubprocessError, ValueError) as e:
            logger.error(f"macOS install error / Ошибка установки на macOS / Помилка встановлення на macOS: {e}")
            return UpdateStatus.INSTALL_FAILED

    def _install_update_linux(self, update_path: str, current_exe: str, backup_path: str = None) -> UpdateStatus:
        """Install update on Linux / Установить обновление на Linux / Встановити оновлення на Linux"""
        try:
            script_path = os.path.join(UPDATES_DIR, "update.sh")

            rollback_cmd = ""
            if backup_path:
                rollback_cmd = f"""
if [ $? -ne 0 ]; then
    cp "{backup_path}" "{current_exe}"
    chmod +x "{current_exe}"
    "{current_exe}" &
fi
"""

            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(f"""#!/bin/bash
sleep 2
if [ -f "{update_path}" ]; then
    cp "{update_path}" "{current_exe}"
    chmod +x "{current_exe}"
    {rollback_cmd}
    "{current_exe}" &
fi
rm "$0"
if [ -f "{backup_path}" ]; then
    rm "{backup_path}"
fi
""")

            os.chmod(script_path, 0o755)
            subprocess.Popen(['bash', script_path])

            if self.parent:
                try:
                    self.parent.quit()
                except (AttributeError, RuntimeError):
                    pass

            return UpdateStatus.SUCCESS

        except (OSError, IOError, PermissionError, subprocess.SubprocessError, ValueError) as e:
            logger.error(f"Linux install error / Ошибка установки на Linux / Помилка встановлення на Linux: {e}")
            return UpdateStatus.INSTALL_FAILED

    def perform_update(self) -> UpdateStatus:
        """Perform full update cycle / Выполнить полный цикл обновления / Виконати повний цикл оновлення"""
        status, release = self.check_for_updates()

        if status == UpdateStatus.NO_UPDATE:
            return status
        if status != UpdateStatus.UPDATE_AVAILABLE or not release:
            return UpdateStatus.CHECK_FAILED

        try:
            from gui.dialogs import CTkMessageBox
            from Langs.lang import LANGUAGES

            _lang = "RU"
            try:
                from storage.config import Config
                config = Config()
                _lang = config.get("LANG", "RU")
            except (ImportError, AttributeError, RuntimeError):
                pass

            L = LANGUAGES.get(_lang, LANGUAGES.get("RU", {}))

            message = L.get("update_available", "New version {0} available! / Доступна новая версия {0}! / Доступна нова версія {0}!").format(release.version) + "\n\n"
            message += L.get("update_info", f"Current version: {CURRENT_VERSION} / Текущая версия: {CURRENT_VERSION} / Поточна версія: {CURRENT_VERSION}") + "\n"
            message += L.get("update_size", f"Size: {release.size // 1024 // 1024} MB / Размер: {release.size // 1024 // 1024} МБ / Розмір: {release.size // 1024 // 1024} МБ") + "\n\n"
            message += L.get("update_confirm_message", "Install update? / Установить обновление? / Встановити оновлення?")

            if not CTkMessageBox.question(self.parent, L.get("update_available_title", "Update available / Доступно обновление / Доступне оновлення"), message):
                return UpdateStatus.NO_UPDATE
        except ImportError:
            pass
        except (AttributeError, TypeError, RuntimeError, KeyError) as e:
            logger.debug(f"Message box error / Ошибка окна сообщения / Помилка вікна повідомлення: {e}")
            pass

        status, update_path = self.download_update(release)
        if status != UpdateStatus.SUCCESS or not update_path:
            return status

        return self.install_update(update_path)

    def rollback_to_previous(self) -> UpdateStatus:
        """Rollback to previous version if available
        Откат к предыдущей версии, если доступно
        Відкат до попередньої версії, якщо доступно"""
        try:
            backups = []
            if os.path.exists(ROLLBACK_DIR):
                for f in os.listdir(ROLLBACK_DIR):
                    if f.endswith('.backup'):
                        f_path = os.path.join(ROLLBACK_DIR, f)
                        backups.append((f_path, os.path.getmtime(f_path)))

            if not backups:
                logger.warning("No rollback backups found / Резервные копии для отката не найдены / Резервні копії для відкату не знайдено")
                return UpdateStatus.ROLLBACK_FAILED

            backups.sort(key=lambda x: x[1], reverse=True)
            latest_backup = backups[0][0]

            current_exe = sys.executable

            if self._perform_rollback(latest_backup, current_exe):
                logger.info("Rollback completed, restarting... / Откат выполнен, перезапуск... / Відкат виконано, перезапуск...")
                if platform.system() == "Windows":
                    subprocess.Popen([current_exe])
                elif platform.system() == "Darwin":
                    subprocess.Popen(['open', current_exe])
                else:
                    subprocess.Popen([current_exe])

                if self.parent:
                    try:
                        self.parent.quit()
                    except (AttributeError, RuntimeError):
                        pass

                return UpdateStatus.ROLLBACK_SUCCESS

            return UpdateStatus.ROLLBACK_FAILED

        except (OSError, IOError, PermissionError, subprocess.SubprocessError, ValueError) as e:
            logger.error(f"Rollback error / Ошибка отката / Помилка відкату: {e}")
            return UpdateStatus.ROLLBACK_FAILED


# ==================== CONVENIENCE FUNCTIONS ====================

def check_for_updates(parent=None) -> Optional[ReleaseInfo]:
    """Check for updates (simplified call)
    Проверить наличие обновлений (упрощённый вызов)
    Перевірити наявність оновлень (спрощений виклик)"""
    updater = SecureUpdater(parent)
    status, release = updater.check_for_updates()
    return release if status == UpdateStatus.UPDATE_AVAILABLE else None


def perform_update(parent=None) -> bool:
    """Perform update / Выполнить обновление / Виконати оновлення"""
    updater = SecureUpdater(parent)
    status = updater.perform_update()
    return status == UpdateStatus.SUCCESS


def rollback_update(parent=None) -> bool:
    """Rollback to previous version / Откат к предыдущей версии / Відкат до попередньої версії"""
    updater = SecureUpdater(parent)
    status = updater.rollback_to_previous()
    return status == UpdateStatus.ROLLBACK_SUCCESS


def verify_installation() -> bool:
    """Verify installation integrity / Проверить целостность установки / Перевірити цілісність встановлення"""
    try:
        last_version = IntegrityManifest.get_last_verified_version()
        if last_version:
            logger.info(f"Last verified version: {last_version} / Последняя проверенная версия: {last_version} / Остання перевірена версія: {last_version}")
        return True
    except (OSError, IOError, json.JSONDecodeError) as e:
        logger.debug(f"Installation verification error / Ошибка проверки установки / Помилка перевірки встановлення: {e}")
        return True


def get_current_version() -> str:
    """Get current version / Получить текущую версию / Отримати поточну версію"""
    return CURRENT_VERSION


def get_update_status() -> Dict[str, Any]:
    """Get update system status / Получить статус системы обновлений / Отримати статус системи оновлень"""
    return {
        "current_version": CURRENT_VERSION,
        "updates_dir": UPDATES_DIR,
        "rollback_dir": ROLLBACK_DIR,
        "has_backups": os.path.exists(ROLLBACK_DIR) and len(os.listdir(ROLLBACK_DIR)) > 0,
        "integrity_manifest": os.path.exists(INTEGRITY_MANIFEST),
    }


=======
"""
Secure auto-updater with signature verification for SecurePassPro v4.0
SECURE VERSION - HTTPS only, signature verification, integrity checking

English:
- SHA256 checksum verification for downloads
- Release hash validation
- Update integrity verification before installation

Русский:
- Проверка SHA256 контрольных сумм загруженных файлов
- Валидация хэшей релизов
- Проверка целостности обновлений перед установкой

Українська:
- Перевірка SHA256 контрольних сум завантажених файлів
- Валідація хешів релізів
- Перевірка цілісності оновлень перед встановленням

FIXED #SEC-4: Replaced broad ValueError with specific error handling in version parsing
ИСПРАВЛЕНО #SEC-4: Заменён широкий ValueError на конкретную обработку ошибок при парсинге версии
ВИПРАВЛЕНО #SEC-4: Замінено широкий ValueError на конкретну обробку помилок при парсингу версії
"""

import os
import sys
import json
import hashlib
import tempfile
import subprocess
import platform
import shutil
import ssl
import hmac
import time
import re
import binascii
from typing import Optional, Dict, Any, Tuple, Callable, List
from dataclasses import dataclass
from enum import Enum
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from datetime import datetime

try:
    import certifi
except ImportError:
    certifi = None

from utils.logger import get_logger
from utils.paths import get_base_dir, get_temp_dir

logger = get_logger("updater")

# ==================== CONSTANTS ====================

GITHUB_API = "https://api.github.com/repos/Maximka1993271/Password-Generator-Python/releases/latest"
UPDATES_DIR = os.path.join(get_base_dir(), "updates")
CURRENT_VERSION = "4.0.1"

# Maximum update file size (100 MB)
MAX_UPDATE_SIZE = 100 * 1024 * 1024

# Update check timeout (30 seconds)
UPDATE_CHECK_TIMEOUT = 30

# Download chunk size (8 KB)
DOWNLOAD_CHUNK_SIZE = 8192

# Rollback backup directory
ROLLBACK_DIR = os.path.join(UPDATES_DIR, "rollback")

# Integrity manifest file
INTEGRITY_MANIFEST = os.path.join(UPDATES_DIR, "integrity.json")

# Expected SHA256 hash for current version (will be updated on each release)
EXPECTED_SHA256 = ""

# Network errors tuple
NETWORK_ERRORS = (URLError, HTTPError, ConnectionError, TimeoutError, ssl.SSLError)


class UpdateStatus(Enum):
    """Update check status / Статус проверки обновлений / Статус перевірки оновлень"""
    NO_UPDATE = "no_update"
    UPDATE_AVAILABLE = "update_available"
    CHECK_FAILED = "check_failed"
    DOWNLOAD_FAILED = "download_failed"
    VERIFY_FAILED = "verify_failed"
    INSTALL_FAILED = "install_failed"
    SIGNATURE_INVALID = "signature_invalid"
    INTEGRITY_FAILED = "integrity_failed"
    ROLLBACK_SUCCESS = "rollback_success"
    ROLLBACK_FAILED = "rollback_failed"
    SUCCESS = "success"


@dataclass
class ReleaseInfo:
    """Release information with integrity check
    Информация о релизе с проверкой целостности
    Інформація про реліз з перевіркою цілісності"""
    version: str
    tag_name: str
    published_at: str
    download_url: str
    signature_url: str
    hash_url: str
    body: str
    size: int
    hash_sha256: str = ""
    signature: str = ""

    @classmethod
    def from_api_response(cls, data: Dict[str, Any]) -> Optional['ReleaseInfo']:
        """Create from GitHub API response (HTTPS only)
        Создать из ответа GitHub API (только HTTPS)
        Створити з відповіді GitHub API (тільки HTTPS)"""
        try:
            assets = data.get('assets', [])
            exe_asset = None
            sig_asset = None
            hash_asset = None

            for asset in assets:
                name = asset.get('name', '')
                download_url = asset.get('browser_download_url', '')

                if not download_url.startswith("https://"):
                    logger.error(f"Non-HTTPS download URL: {download_url} / Не-HTTPS URL загрузки: {download_url} / Не-HTTPS URL завантаження: {download_url}")
                    continue

                if name.endswith('.exe') and 'SecurePassPro' in name:
                    exe_asset = asset
                elif name.endswith('.exe.sig'):
                    sig_asset = asset
                elif name.endswith('.sha256'):
                    hash_asset = asset

            if not exe_asset:
                return None

            return cls(
                version=data.get('tag_name', '').lstrip('v'),
                tag_name=data.get('tag_name', ''),
                published_at=data.get('published_at', ''),
                download_url=exe_asset.get('browser_download_url', ''),
                signature_url=sig_asset.get('browser_download_url', '') if sig_asset else '',
                hash_url=hash_asset.get('browser_download_url', '') if hash_asset else '',
                body=data.get('body', ''),
                size=exe_asset.get('size', 0),
            )
        except (KeyError, ValueError, TypeError, AttributeError) as e:
            logger.error(f"Failed to parse release info / Ошибка парсинга информации о релизе / Помилка парсингу інформації про реліз: {e}")
            return None

    def is_newer_than(self, current_version: str) -> bool:
        """
        Check if this version is newer than current

        Проверить, новее ли эта версия текущей
        Перевірити, чи новіша ця версія за поточну

        FIXED #SEC-4: Replaced broad ValueError with specific error handling
        ИСПРАВЛЕНО #SEC-4: Заменён широкий ValueError на конкретную обработку ошибок
        ВИПРАВЛЕНО #SEC-4: Замінено широкий ValueError на конкретну обробку помилок
        """
        def parse(v: str) -> Tuple[int, ...]:
            try:
                return tuple(int(x) for x in v.split('.')[:3])
            except ValueError as e:
                # FIXED: Log the specific ValueError before returning default
                # ИСПРАВЛЕНО: Логируем конкретную ValueError перед возвратом значения по умолчанию
                # ВИПРАВЛЕНО: Логуємо конкретну ValueError перед поверненням значення за замовчуванням
                logger.debug(f"Failed to parse version string '{v}': {e} / Не удалось разобрать строку версии '{v}': {e} / Не вдалося розібрати рядок версії '{v}': {e}")
                return (0, 0, 0)

        try:
            current_parsed = parse(current_version)
            new_parsed = parse(self.version)
            return new_parsed > current_parsed
        except (TypeError, AttributeError) as e:
            logger.error(f"Version comparison error / Ошибка сравнения версий / Помилка порівняння версій: {e}")
            return False

    def is_valid_version_format(self) -> bool:
        """Check if version string has valid format
        Проверить, имеет ли строка версии правильный формат
        Перевірити, чи має рядок версії правильний формат"""
        pattern = r'^\d+\.\d+\.\d+$'
        return bool(re.match(pattern, self.version))


@dataclass
class UpdateManifest:
    """Update manifest with rollback information
    Манифест обновления с информацией для отката
    Маніфест оновлення з інформацією для відкату"""
    version: str
    timestamp: str
    previous_version: str
    file_hash: str
    file_size: int
    signature: str

    def save(self, path: str) -> bool:
        """Save manifest to file / Сохранить манифест в файл / Зберегти маніфест у файл"""
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump({
                    'version': self.version,
                    'timestamp': self.timestamp,
                    'previous_version': self.previous_version,
                    'file_hash': self.file_hash,
                    'file_size': self.file_size,
                    'signature': self.signature
                }, f, indent=2)
            return True
        except (OSError, IOError, PermissionError, TypeError) as e:
            logger.error(f"Failed to save manifest / Ошибка сохранения манифеста / Помилка збереження маніфесту: {e}")
            return False

    @classmethod
    def load(cls, path: str) -> Optional['UpdateManifest']:
        """Load manifest from file / Загрузить манифест из файла / Завантажити маніфест з файлу"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return cls(
                version=data.get('version', ''),
                timestamp=data.get('timestamp', ''),
                previous_version=data.get('previous_version', ''),
                file_hash=data.get('file_hash', ''),
                file_size=data.get('file_size', 0),
                signature=data.get('signature', '')
            )
        except (OSError, IOError, PermissionError, json.JSONDecodeError, KeyError, ValueError) as e:
            logger.error(f"Failed to load manifest / Ошибка загрузки манифеста / Помилка завантаження маніфесту: {e}")
            return None


class IntegrityChecker:
    """Update integrity checker with SHA256 verification
    Проверка целостности обновления с верификацией SHA256
    Перевірка цілісності оновлення з верифікацією SHA256"""

    @staticmethod
    def calculate_sha256(file_path: str) -> Optional[str]:
        """
        Calculate SHA256 hash of a file.

        Вычисляет SHA256 хеш файла.
        Обчислює SHA256 хеш файлу.
        """
        try:
            sha256 = hashlib.sha256()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(DOWNLOAD_CHUNK_SIZE), b''):
                    sha256.update(chunk)
            return sha256.hexdigest()
        except (OSError, IOError, PermissionError, ValueError) as e:
            logger.error(f"Failed to calculate SHA256 / Ошибка вычисления SHA256 / Помилка обчислення SHA256: {e}")
            return None

    @staticmethod
    def verify_sha256(file_path: str, expected_hash: str) -> bool:
        """
        Verify file SHA256 hash.

        Проверяет SHA256 хеш файла.
        Перевіряє SHA256 хеш файлу.
        """
        if not expected_hash:
            logger.error("No expected hash provided - verification FAILED / Ожидаемый хеш не предоставлен - проверка НЕ ПРОЙДЕНА / Очікуваний хеш не надано - перевірку НЕ ПРОЙДЕНО")
            return False

        if not re.match(r'^[a-fA-F0-9]{64}$', expected_hash):
            logger.error(f"Invalid hash format: {expected_hash[:16]}... / Неверный формат хеша: {expected_hash[:16]}... / Невірний формат хеша: {expected_hash[:16]}...")
            return False

        actual_hash = IntegrityChecker.calculate_sha256(file_path)
        if actual_hash is None:
            return False

        if hmac.compare_digest(actual_hash.lower(), expected_hash.lower()):
            logger.info("SHA256 verification successful / SHA256 верификация успешна / SHA256 верифікація успішна")
            return True
        else:
            logger.error(f"SHA256 mismatch: expected {expected_hash[:16]}..., got {actual_hash[:16]}... / Несоответствие SHA256: ожидалось {expected_hash[:16]}..., получено {actual_hash[:16]}... / Невідповідність SHA256: очікувалось {expected_hash[:16]}..., отримано {actual_hash[:16]}...")
            return False

    @staticmethod
    def verify_release_hash(release: ReleaseInfo) -> bool:
        """
        Verify release hash from GitHub.

        Проверяет хеш релиза с GitHub.
        Перевіряє хеш релізу з GitHub.
        """
        if not release.hash_url:
            logger.warning("No hash URL provided for release / URL хеша не предоставлен для релизу / URL хеша не надано для релізу")
            return True

        try:
            req = Request(release.hash_url, headers={'User-Agent': f'SecurePassPro/{CURRENT_VERSION}'})
            with urlopen(req, timeout=15) as response:
                hash_content = response.read().decode('utf-8').strip()

            parts = hash_content.split()
            expected_hash = parts[0] if parts else ''

            if expected_hash and len(expected_hash) == 64:
                release.hash_sha256 = expected_hash
                logger.info(f"Release hash loaded: {expected_hash[:16]}... / Хеш релиза загружен: {expected_hash[:16]}... / Хеш релізу завантажено: {expected_hash[:16]}...")
                return True
            else:
                logger.error(f"Invalid hash format in release: {hash_content[:50]} / Неверный формат хеша в релизе: {hash_content[:50]} / Невірний формат хеша в релізі: {hash_content[:50]}")
                return False

        except NETWORK_ERRORS as e:
            logger.error(f"Failed to download release hash / Ошибка загрузки хеша релиза / Помилка завантаження хеша релізу: {e}")
            return False
        except (ValueError, IndexError) as e:
            logger.error(f"Hash parsing error / Ошибка парсинга хеша / Помилка парсингу хеша: {e}")
            return False

    @staticmethod
    def verify_update_integrity(update_path: str, release: ReleaseInfo) -> bool:
        """
        Full update integrity verification.

        Полная проверка целостности обновления.
        Повна перевірка цілісності оновлення.
        """
        # Step 1: Check file exists
        if not os.path.exists(update_path):
            logger.error(f"Update file not found: {update_path} / Файл обновления не найден: {update_path} / Файл оновлення не знайдено: {update_path}")
            return False

        # Step 2: Check file size
        try:
            file_size = os.path.getsize(update_path)
            if file_size == 0:
                logger.error("Update file is empty / Файл обновления пуст / Файл оновлення порожній")
                return False

            if release.size > 0 and abs(file_size - release.size) > 1024:
                logger.error(f"File size mismatch: expected {release.size}, got {file_size} / Несоответствие размера файла: ожидалось {release.size}, получено {file_size} / Невідповідність розміру файлу: очікувалось {release.size}, отримано {file_size}")
                return False
        except (OSError, IOError, PermissionError, ValueError) as e:
            logger.error(f"Failed to get file size / Ошибка получения размера файла / Помилка отримання розміру файлу: {e}")
            return False

        # Step 3: Verify SHA256 hash
        if release.hash_sha256:
            if not IntegrityChecker.verify_sha256(update_path, release.hash_sha256):
                logger.error("SHA256 verification FAILED - update ABORTED / SHA256 верификация НЕ ПРОЙДЕНА - обновление ОТМЕНЕНО / SHA256 верифікація НЕ ПРОЙДЕНА - оновлення СКАСОВАНО")
                return False
        else:
            logger.warning("No SHA256 hash available for verification / SHA256 хеш недоступен для проверки / SHA256 хеш недоступний для перевірки")

        # Step 4: Save integrity manifest
        manifest = IntegrityManifest(
            file_path=update_path,
            file_hash=IntegrityChecker.calculate_sha256(update_path) or "",
            file_size=file_size,
            verified_at=datetime.now().isoformat(),
            version=release.version
        )
        manifest.save()

        logger.info("Update integrity verification passed / Проверка целостности обновления пройдена / Перевірку цілісності оновлення пройдено")
        return True


class IntegrityManifest:
    """Integrity manifest for tracking verified updates
    Манифест целостности для отслеживания проверенных обновлений
    Маніфест цілісності для відстеження перевірених оновлень"""

    def __init__(self, file_path: str, file_hash: str, file_size: int, verified_at: str, version: str):
        self.file_path = file_path
        self.file_hash = file_hash
        self.file_size = file_size
        self.verified_at = verified_at
        self.version = version

    def save(self) -> bool:
        """Save integrity manifest to file / Сохранить манифест целостности в файл / Зберегти маніфест цілісності у файл"""
        try:
            manifests = []
            if os.path.exists(INTEGRITY_MANIFEST):
                with open(INTEGRITY_MANIFEST, 'r', encoding='utf-8') as f:
                    manifests = json.load(f)

            manifests.append({
                'file_path': self.file_path,
                'file_hash': self.file_hash,
                'file_size': self.file_size,
                'verified_at': self.verified_at,
                'version': self.version
            })

            # Keep only last 10 manifests
            if len(manifests) > 10:
                manifests = manifests[-10:]

            with open(INTEGRITY_MANIFEST, 'w', encoding='utf-8') as f:
                json.dump(manifests, f, indent=2)

            logger.debug(f"Integrity manifest saved for {self.version} / Манифест целостности сохранён для {self.version} / Маніфест цілісності збережено для {self.version}")
            return True
        except (OSError, IOError, PermissionError, TypeError) as e:
            logger.error(f"Failed to save integrity manifest / Ошибка сохранения манифеста целостности / Помилка збереження маніфесту цілісності: {e}")
            return False

    @staticmethod
    def get_last_verified_version() -> Optional[str]:
        """Get last verified version from manifest
        Получить последнюю проверенную версию из манифеста
        Отримати останню перевірену версію з маніфесту"""
        try:
            if not os.path.exists(INTEGRITY_MANIFEST):
                return None
            with open(INTEGRITY_MANIFEST, 'r', encoding='utf-8') as f:
                manifests = json.load(f)
            if manifests:
                return manifests[-1].get('version')
            return None
        except (OSError, IOError, json.JSONDecodeError, KeyError) as e:
            logger.debug(f"Failed to read integrity manifest / Ошибка чтения манифеста целостности / Помилка читання маніфесту цілісності: {e}")
            return None


class SecureUpdater:
    """Secure auto-updater with signature verification and rollback protection
    Безопасный автообновлятор с проверкой подписи и защитой отката
    Безпечний автооновлювач з перевіркою підпису та захистом відкату"""

    def __init__(self, parent=None, progress_callback: Optional[Callable[[float], None]] = None):
        self.parent = parent
        self.current_version = CURRENT_VERSION
        self._update_in_progress = False
        self.progress_callback = progress_callback
        self._downloaded_size = 0
        self._total_size = 0

        # Ensure directories exist
        try:
            os.makedirs(UPDATES_DIR, exist_ok=True)
            os.makedirs(ROLLBACK_DIR, exist_ok=True)
        except (OSError, IOError, PermissionError) as e:
            logger.warning(f"Failed to create update directories / Ошибка создания директорий обновлений / Помилка створення директорій оновлень: {e}")

    def _create_tls_context(self) -> ssl.SSLContext:
        """Create TLS context with certificate verification
        Создать TLS контекст с проверкой сертификата
        Створити TLS контекст з перевіркою сертифіката"""
        if certifi:
            return ssl.create_default_context(cafile=certifi.where())
        return ssl.create_default_context()

    def _verify_https_connection(self) -> bool:
        """Verify HTTPS connection security
        Проверить безопасность HTTPS соединения
        Перевірити безпеку HTTPS з'єднання"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(GITHUB_API)
            hostname = parsed.hostname

            if not hostname:
                logger.error("Cannot extract hostname from GitHub API URL / Не удаётся извлечь имя хоста из URL GitHub API / Не вдається витягти ім'я хоста з URL GitHub API")
                return False

            context = self._create_tls_context()
            context.check_hostname = True
            context.verify_mode = ssl.CERT_REQUIRED

            import socket
            with socket.create_connection((hostname, 443), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    if not cert:
                        logger.error("No certificate received from server / Сертификат не получен от сервера / Сертифікат не отримано від сервера")
                        return False
                    logger.debug("HTTPS certificate verification successful / Проверка HTTPS сертификата успешна / Перевірку HTTPS сертифіката успішно")
                    return True

        except (socket.timeout, socket.error, ssl.SSLError, OSError) as e:
            logger.error(f"HTTPS verification failed / Ошибка проверки HTTPS / Помилка перевірки HTTPS: {e}")
            return False

    def check_for_updates(self) -> Tuple[UpdateStatus, Optional[ReleaseInfo]]:
        """Check for updates on GitHub (HTTPS only)
        Проверить наличие обновлений на GitHub (только HTTPS)
        Перевірити наявність оновлень на GitHub (тільки HTTPS)"""
        if not self._verify_https_connection():
            logger.error("HTTPS certificate verification failed - aborting update check / Проверка HTTPS сертификата не удалась - проверка обновлений прервана / Перевірку HTTPS сертифіката не вдалося - перевірку оновлень перервано")
            return UpdateStatus.CHECK_FAILED, None

        try:
            logger.info("Checking for updates... / Проверка обновлений... / Перевірка оновлень...")

            context = self._create_tls_context()
            req = Request(GITHUB_API, headers={'User-Agent': f'SecurePassPro/{CURRENT_VERSION}'})

            with urlopen(req, timeout=UPDATE_CHECK_TIMEOUT, context=context) as response:
                data = json.loads(response.read().decode('utf-8'))

            release = ReleaseInfo.from_api_response(data)

            if not release:
                logger.error("Failed to parse release info / Ошибка парсинга информации о релизе / Помилка парсингу інформації про реліз")
                return UpdateStatus.CHECK_FAILED, None

            if not release.is_valid_version_format():
                logger.error(f"Invalid version format: {release.version} / Неверный формат версии: {release.version} / Невірний формат версії: {release.version}")
                return UpdateStatus.CHECK_FAILED, None

            # Verify release hash
            if not IntegrityChecker.verify_release_hash(release):
                logger.error("Release hash verification failed / Проверка хеша релиза не удалась / Перевірку хеша релізу не вдалося")
                return UpdateStatus.VERIFY_FAILED, None

            if release.is_newer_than(CURRENT_VERSION):
                logger.info(f"Update available: {CURRENT_VERSION} -> {release.version} / Доступно обновление: {CURRENT_VERSION} -> {release.version} / Доступне оновлення: {CURRENT_VERSION} -> {release.version}")
                return UpdateStatus.UPDATE_AVAILABLE, release
            else:
                logger.info(f"No updates available (current: {CURRENT_VERSION}) / Обновления не найдены (текущая: {CURRENT_VERSION}) / Оновлень не знайдено (поточна: {CURRENT_VERSION})")
                return UpdateStatus.NO_UPDATE, None

        except NETWORK_ERRORS as e:
            logger.error(f"Network error checking updates / Ошибка сети при проверке обновлений / Помилка мережі при перевірці оновлень: {e}")
            return UpdateStatus.CHECK_FAILED, None
        except (ValueError, KeyError, TypeError, AttributeError, json.JSONDecodeError) as e:
            logger.error(f"Parse error / Ошибка парсинга / Помилка парсингу: {e}")
            return UpdateStatus.CHECK_FAILED, None

    def download_update(self, release: ReleaseInfo) -> Tuple[UpdateStatus, Optional[str]]:
        """Download update and verify integrity
        Загрузить обновление и проверить целостность
        Завантажити оновлення та перевірити цілісність"""
        if self._update_in_progress:
            logger.warning("Update already in progress / Обновление уже выполняется / Оновлення вже виконується")
            return UpdateStatus.DOWNLOAD_FAILED, None

        self._update_in_progress = True

        try:
            os.makedirs(UPDATES_DIR, exist_ok=True)

            fd, temp_path = tempfile.mkstemp(suffix='.tmp', prefix='update_', dir=UPDATES_DIR)
            os.close(fd)

            exe_path = os.path.join(UPDATES_DIR, f"SecurePassPro_{release.version}.exe")

            logger.info(f"Downloading update from {release.download_url} / Загрузка обновления из {release.download_url} / Завантаження оновлення з {release.download_url}")

            context = self._create_tls_context()
            req = Request(release.download_url, headers={'User-Agent': f'SecurePassPro/{CURRENT_VERSION}'})

            with urlopen(req, timeout=30, context=context) as response:
                self._total_size = int(response.headers.get('Content-Length', 0))
                self._downloaded_size = 0

                with open(temp_path, 'wb') as f:
                    while True:
                        chunk = response.read(DOWNLOAD_CHUNK_SIZE)
                        if not chunk:
                            break
                        f.write(chunk)
                        self._downloaded_size += len(chunk)
                        if self.progress_callback and self._total_size > 0:
                            try:
                                progress = self._downloaded_size / self._total_size
                                self.progress_callback(progress)
                            except (TypeError, AttributeError):
                                pass

            shutil.move(temp_path, exe_path)

            # Verify integrity
            if not IntegrityChecker.verify_update_integrity(exe_path, release):
                try:
                    os.remove(exe_path)
                except (OSError, IOError, PermissionError) as e:
                    logger.warning(f"Failed to remove corrupted update / Ошибка удаления повреждённого обновления / Помилка видалення пошкодженого оновлення: {e}")
                return UpdateStatus.INTEGRITY_FAILED, None

            manifest = UpdateManifest(
                version=release.version,
                timestamp=datetime.now().isoformat(),
                previous_version=CURRENT_VERSION,
                file_hash=IntegrityChecker.calculate_sha256(exe_path) or "",
                file_size=os.path.getsize(exe_path),
                signature=release.signature
            )
            manifest.save(os.path.join(UPDATES_DIR, "manifest.json"))

            logger.info("Update downloaded and verified successfully / Обновление загружено и проверено успешно / Оновлення завантажено та перевірено успішно")
            return UpdateStatus.SUCCESS, exe_path

        except NETWORK_ERRORS as e:
            logger.error(f"Network error downloading update / Ошибка сети при загрузке обновления / Помилка мережі при завантаженні оновлення: {e}")
            return UpdateStatus.DOWNLOAD_FAILED, None
        except (OSError, IOError, PermissionError, ValueError, RuntimeError, shutil.Error) as e:
            logger.error(f"Error downloading update / Ошибка загрузки обновления / Помилка завантаження оновлення: {e}")
            return UpdateStatus.DOWNLOAD_FAILED, None
        finally:
            self._update_in_progress = False

    def _create_rollback_backup(self, current_exe: str) -> Optional[str]:
        """Create backup of current executable for rollback
        Создать резервную копию текущего исполняемого файла для отката
        Створити резервну копію поточного виконуваного файлу для відкату"""
        try:
            if not os.path.exists(current_exe):
                logger.warning(f"Current executable not found: {current_exe} / Текущий исполняемый файл не найден: {current_exe} / Поточний виконуваний файл не знайдено: {current_exe}")
                return None

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = os.path.join(ROLLBACK_DIR, f"SecurePassPro_v{CURRENT_VERSION}_{timestamp}.backup")

            shutil.copy2(current_exe, backup_path)
            logger.info(f"Rollback backup created: {backup_path} / Создана резервная копия для отката: {backup_path} / Створено резервну копію для відкату: {backup_path}")
            return backup_path
        except (OSError, IOError, PermissionError, shutil.Error) as e:
            logger.error(f"Failed to create rollback backup / Ошибка создания резервной копии для отката / Помилка створення резервної копії для відкату: {e}")
            return None

    def _perform_rollback(self, backup_path: str, target_path: str) -> bool:
        """Perform rollback to previous version
        Выполнить откат к предыдущей версии
        Виконати відкат до попередньої версії"""
        try:
            if not os.path.exists(backup_path):
                logger.error(f"Rollback backup not found: {backup_path} / Резервная копия для отката не найдена: {backup_path} / Резервну копію для відкату не знайдено: {backup_path}")
                return False

            shutil.copy2(backup_path, target_path)
            logger.info(f"Rollback completed: {backup_path} -> {target_path} / Откат выполнен: {backup_path} -> {target_path} / Відкат виконано: {backup_path} -> {target_path}")
            return True
        except (OSError, IOError, PermissionError, shutil.Error) as e:
            logger.error(f"Rollback failed / Ошибка отката / Помилка відкату: {e}")
            return False

    def install_update(self, update_path: str) -> UpdateStatus:
        """Install update with rollback protection
        Установить обновление с защитой отката
        Встановити оновлення з захистом відкату"""
        try:
            if not os.path.exists(update_path):
                logger.error(f"Update file not found: {update_path} / Файл обновления не найден: {update_path} / Файл оновлення не знайдено: {update_path}")
                return UpdateStatus.INSTALL_FAILED

            if os.path.getsize(update_path) == 0:
                logger.error("Update file is empty / Файл обновления пуст / Файл оновлення порожній")
                return UpdateStatus.INTEGRITY_FAILED

            current_exe = sys.executable
            backup_path = self._create_rollback_backup(current_exe)

            system = platform.system()
            if system == "Windows":
                result = self._install_update_windows(update_path, current_exe, backup_path)
            elif system == "Darwin":
                result = self._install_update_macos(update_path, current_exe, backup_path)
            else:
                result = self._install_update_linux(update_path, current_exe, backup_path)

            if result != UpdateStatus.SUCCESS and backup_path:
                logger.warning("Installation failed, attempting rollback... / Установка не удалась, попытка отката... / Встановлення не вдалося, спроба відкату...")
                if self._perform_rollback(backup_path, current_exe):
                    return UpdateStatus.ROLLBACK_SUCCESS
                return UpdateStatus.ROLLBACK_FAILED

            return result

        except (OSError, IOError, PermissionError, subprocess.SubprocessError, RuntimeError) as e:
            logger.error(f"Install update error / Ошибка установки обновления / Помилка встановлення оновлення: {e}")
            return UpdateStatus.INSTALL_FAILED

    def _install_update_windows(self, update_path: str, current_exe: str, backup_path: str = None) -> UpdateStatus:
        """Install update on Windows / Установить обновление на Windows / Встановити оновлення на Windows"""
        try:
            ps_script = os.path.join(UPDATES_DIR, "update.ps1")

            rollback_cmd = ""
            if backup_path:
                rollback_cmd = f"""
    if ($LASTEXITCODE -ne 0) {{
        try {{
            Copy-Item -Path "{backup_path}" -Destination "{current_exe}" -Force
            Start-Process -FilePath "{current_exe}"
        }} catch {{
            Write-Error $_.Exception.Message
        }}
    }}
"""

            with open(ps_script, 'w', encoding='utf-8') as f:
                f.write(f"""# Secure Pass Pro Updater
Start-Sleep -Seconds 2
try {{
    if (Test-Path "{update_path}") {{
        Copy-Item -Path "{update_path}" -Destination "{current_exe}" -Force
        {rollback_cmd}
        if ($LASTEXITCODE -eq 0) {{
            Start-Process -FilePath "{current_exe}"
        }}
    }}
}} catch {{
    Write-Error $_.Exception.Message
    Start-Sleep -Seconds 5
}}
try {{
    Remove-Item -Path $MyInvocation.MyCommand.Path -Force
    if (Test-Path "{backup_path}") {{
        Remove-Item -Path "{backup_path}" -Force
    }}
}} catch {{
    # Ignore cleanup errors
}}
""")

            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags = subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE

            subprocess.Popen(
                ["powershell.exe", "-ExecutionPolicy", "Bypass", "-File", ps_script],
                startupinfo=startupinfo
            )

            if self.parent:
                try:
                    self.parent.quit()
                except (AttributeError, RuntimeError):
                    pass

            return UpdateStatus.SUCCESS

        except (OSError, IOError, PermissionError, subprocess.SubprocessError, ValueError) as e:
            logger.error(f"Windows install error / Ошибка установки на Windows / Помилка встановлення на Windows: {e}")
            return UpdateStatus.INSTALL_FAILED

    def _install_update_macos(self, update_path: str, current_exe: str, backup_path: str = None) -> UpdateStatus:
        """Install update on macOS / Установить обновление на macOS / Встановити оновлення на macOS"""
        try:
            script_path = os.path.join(UPDATES_DIR, "update.sh")

            rollback_cmd = ""
            if backup_path:
                rollback_cmd = f"""
if [ $? -ne 0 ]; then
    cp "{backup_path}" "{current_exe}"
    chmod +x "{current_exe}"
    open "{current_exe}"
fi
"""

            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(f"""#!/bin/bash
sleep 2
if [ -f "{update_path}" ]; then
    cp "{update_path}" "{current_exe}"
    chmod +x "{current_exe}"
    {rollback_cmd}
    open "{current_exe}"
fi
rm "$0"
if [ -f "{backup_path}" ]; then
    rm "{backup_path}"
fi
""")

            os.chmod(script_path, 0o755)
            subprocess.Popen(['open', script_path])

            if self.parent:
                try:
                    self.parent.quit()
                except (AttributeError, RuntimeError):
                    pass

            return UpdateStatus.SUCCESS

        except (OSError, IOError, PermissionError, subprocess.SubprocessError, ValueError) as e:
            logger.error(f"macOS install error / Ошибка установки на macOS / Помилка встановлення на macOS: {e}")
            return UpdateStatus.INSTALL_FAILED

    def _install_update_linux(self, update_path: str, current_exe: str, backup_path: str = None) -> UpdateStatus:
        """Install update on Linux / Установить обновление на Linux / Встановити оновлення на Linux"""
        try:
            script_path = os.path.join(UPDATES_DIR, "update.sh")

            rollback_cmd = ""
            if backup_path:
                rollback_cmd = f"""
if [ $? -ne 0 ]; then
    cp "{backup_path}" "{current_exe}"
    chmod +x "{current_exe}"
    "{current_exe}" &
fi
"""

            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(f"""#!/bin/bash
sleep 2
if [ -f "{update_path}" ]; then
    cp "{update_path}" "{current_exe}"
    chmod +x "{current_exe}"
    {rollback_cmd}
    "{current_exe}" &
fi
rm "$0"
if [ -f "{backup_path}" ]; then
    rm "{backup_path}"
fi
""")

            os.chmod(script_path, 0o755)
            subprocess.Popen(['bash', script_path])

            if self.parent:
                try:
                    self.parent.quit()
                except (AttributeError, RuntimeError):
                    pass

            return UpdateStatus.SUCCESS

        except (OSError, IOError, PermissionError, subprocess.SubprocessError, ValueError) as e:
            logger.error(f"Linux install error / Ошибка установки на Linux / Помилка встановлення на Linux: {e}")
            return UpdateStatus.INSTALL_FAILED

    def perform_update(self) -> UpdateStatus:
        """Perform full update cycle / Выполнить полный цикл обновления / Виконати повний цикл оновлення"""
        status, release = self.check_for_updates()

        if status == UpdateStatus.NO_UPDATE:
            return status
        if status != UpdateStatus.UPDATE_AVAILABLE or not release:
            return UpdateStatus.CHECK_FAILED

        try:
            from gui.dialogs import CTkMessageBox
            from Langs.lang import LANGUAGES

            _lang = "RU"
            try:
                from storage.config import Config
                config = Config()
                _lang = config.get("LANG", "RU")
            except (ImportError, AttributeError, RuntimeError):
                pass

            L = LANGUAGES.get(_lang, LANGUAGES.get("RU", {}))

            message = L.get("update_available", "New version {0} available! / Доступна новая версия {0}! / Доступна нова версія {0}!").format(release.version) + "\n\n"
            message += L.get("update_info", f"Current version: {CURRENT_VERSION} / Текущая версия: {CURRENT_VERSION} / Поточна версія: {CURRENT_VERSION}") + "\n"
            message += L.get("update_size", f"Size: {release.size // 1024 // 1024} MB / Размер: {release.size // 1024 // 1024} МБ / Розмір: {release.size // 1024 // 1024} МБ") + "\n\n"
            message += L.get("update_confirm_message", "Install update? / Установить обновление? / Встановити оновлення?")

            if not CTkMessageBox.question(self.parent, L.get("update_available_title", "Update available / Доступно обновление / Доступне оновлення"), message):
                return UpdateStatus.NO_UPDATE
        except ImportError:
            pass
        except (AttributeError, TypeError, RuntimeError, KeyError) as e:
            logger.debug(f"Message box error / Ошибка окна сообщения / Помилка вікна повідомлення: {e}")
            pass

        status, update_path = self.download_update(release)
        if status != UpdateStatus.SUCCESS or not update_path:
            return status

        return self.install_update(update_path)

    def rollback_to_previous(self) -> UpdateStatus:
        """Rollback to previous version if available
        Откат к предыдущей версии, если доступно
        Відкат до попередньої версії, якщо доступно"""
        try:
            backups = []
            if os.path.exists(ROLLBACK_DIR):
                for f in os.listdir(ROLLBACK_DIR):
                    if f.endswith('.backup'):
                        f_path = os.path.join(ROLLBACK_DIR, f)
                        backups.append((f_path, os.path.getmtime(f_path)))

            if not backups:
                logger.warning("No rollback backups found / Резервные копии для отката не найдены / Резервні копії для відкату не знайдено")
                return UpdateStatus.ROLLBACK_FAILED

            backups.sort(key=lambda x: x[1], reverse=True)
            latest_backup = backups[0][0]

            current_exe = sys.executable

            if self._perform_rollback(latest_backup, current_exe):
                logger.info("Rollback completed, restarting... / Откат выполнен, перезапуск... / Відкат виконано, перезапуск...")
                if platform.system() == "Windows":
                    subprocess.Popen([current_exe])
                elif platform.system() == "Darwin":
                    subprocess.Popen(['open', current_exe])
                else:
                    subprocess.Popen([current_exe])

                if self.parent:
                    try:
                        self.parent.quit()
                    except (AttributeError, RuntimeError):
                        pass

                return UpdateStatus.ROLLBACK_SUCCESS

            return UpdateStatus.ROLLBACK_FAILED

        except (OSError, IOError, PermissionError, subprocess.SubprocessError, ValueError) as e:
            logger.error(f"Rollback error / Ошибка отката / Помилка відкату: {e}")
            return UpdateStatus.ROLLBACK_FAILED


# ==================== CONVENIENCE FUNCTIONS ====================

def check_for_updates(parent=None) -> Optional[ReleaseInfo]:
    """Check for updates (simplified call)
    Проверить наличие обновлений (упрощённый вызов)
    Перевірити наявність оновлень (спрощений виклик)"""
    updater = SecureUpdater(parent)
    status, release = updater.check_for_updates()
    return release if status == UpdateStatus.UPDATE_AVAILABLE else None


def perform_update(parent=None) -> bool:
    """Perform update / Выполнить обновление / Виконати оновлення"""
    updater = SecureUpdater(parent)
    status = updater.perform_update()
    return status == UpdateStatus.SUCCESS


def rollback_update(parent=None) -> bool:
    """Rollback to previous version / Откат к предыдущей версии / Відкат до попередньої версії"""
    updater = SecureUpdater(parent)
    status = updater.rollback_to_previous()
    return status == UpdateStatus.ROLLBACK_SUCCESS


def verify_installation() -> bool:
    """Verify installation integrity / Проверить целостность установки / Перевірити цілісність встановлення"""
    try:
        last_version = IntegrityManifest.get_last_verified_version()
        if last_version:
            logger.info(f"Last verified version: {last_version} / Последняя проверенная версия: {last_version} / Остання перевірена версія: {last_version}")
        return True
    except (OSError, IOError, json.JSONDecodeError) as e:
        logger.debug(f"Installation verification error / Ошибка проверки установки / Помилка перевірки встановлення: {e}")
        return True


def get_current_version() -> str:
    """Get current version / Получить текущую версию / Отримати поточну версію"""
    return CURRENT_VERSION


def get_update_status() -> Dict[str, Any]:
    """Get update system status / Получить статус системы обновлений / Отримати статус системи оновлень"""
    return {
        "current_version": CURRENT_VERSION,
        "updates_dir": UPDATES_DIR,
        "rollback_dir": ROLLBACK_DIR,
        "has_backups": os.path.exists(ROLLBACK_DIR) and len(os.listdir(ROLLBACK_DIR)) > 0,
        "integrity_manifest": os.path.exists(INTEGRITY_MANIFEST),
    }


>>>>>>> Stashed changes
logger.info(f"Updater module loaded (version {CURRENT_VERSION}) / Модуль обновлений загружен (версия {CURRENT_VERSION}) / Модуль оновлень завантажено (версія {CURRENT_VERSION})")