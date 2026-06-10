"""
Cloud Sync — WebDAV для Secure Pass Pro
Cloud Sync — WebDAV for Secure Pass Pro
Cloud Sync — WebDAV для Secure Pass Pro

Providers: Nextcloud, ownCloud, Yandex Disk, Box, any WebDAV
Strategies: upload | download | newest (timestamp-based)

Зашифрованный .db файл безопасен для любого облака —
ключ никогда не покидает устройство.

Encrypted .db file is safe for any cloud —
the key never leaves the device.

Зашифрований .db файл безпечний для будь-якої хмари —
ключ ніколи не залишає пристрій.

Usage / Использование / Використання:
    from utils.cloud_sync import WebDAVSync, create_sync_from_config
    sync = WebDAVSync("https://cloud.example.com/dav/", "user", "pass")
    ok, msg = sync.upload("/path/to/passwords.db")
"""
import os
import sys
import shutil
import threading
from typing import Optional, Dict, Any, Tuple

from utils.logger import get_logger

logger = get_logger("cloud_sync")

try:
    import requests
    from requests.auth import HTTPBasicAuth
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    logger.warning("requests not installed — cloud sync unavailable. pip install requests")


class WebDAVSync:
    """WebDAV synchronization client / WebDAV клиент синхронизации / WebDAV клієнт синхронізації"""
    
    DEFAULT_REMOTE = "securepass_db.encrypted"
    CHUNK = 1024 * 1024

    def __init__(self, url: str, username: str, password: str,
                 remote_filename: str = None, timeout: int = 30, verify_ssl: bool = True):
        """
        Initialize WebDAV sync client
        Инициализация WebDAV клиента синхронизации
        Ініціалізація WebDAV клієнта синхронізації
        """
        self.url = url.rstrip("/") + "/"
        self.username = username
        self.password = password
        self.remote_filename = remote_filename or self.DEFAULT_REMOTE
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self._lock = threading.Lock()

    @property
    def remote_url(self) -> str:
        """Get full remote URL / Получить полный удалённый URL / Отримати повну віддалену URL"""
        return self.url + self.remote_filename

    def _auth(self):
        """Get HTTP Basic Auth / Получить HTTP Basic Auth / Отримати HTTP Basic Auth"""
        return HTTPBasicAuth(self.username, self.password)

    def test_connection(self) -> Tuple[bool, str]:
        """
        Test WebDAV connection
        Тестирование WebDAV соединения
        Тестування WebDAV з'єднання
        """
        if not REQUESTS_AVAILABLE:
            return False, "requests not installed / Установите: pip install requests"
        try:
            r = requests.options(self.url, auth=self._auth(), timeout=self.timeout, verify=self.verify_ssl)
            if r.status_code in (200, 207):
                return True, "OK"
            return False, f"HTTP {r.status_code}"
        except requests.exceptions.ConnectionError as e:
            return False, f"Connection error / Ошибка соединения / Помилка з'єднання: {e}"
        except requests.exceptions.Timeout:
            return False, "Timeout / Таймаут / Тайм-аут"
        except requests.exceptions.RequestException as e:
            # FIXED: Separated RequestException from OSError for better error handling
            # ИСПРАВЛЕНО: Отделили RequestException от OSError для лучшей обработки ошибок
            # ВИПРАВЛЕНО: Відокремили RequestException від OSError для кращої обробки помилок
            return False, str(e)
        except OSError as e:
            # FIXED: Handle OSError separately with specific logging
            # ИСПРАВЛЕНО: Обрабатываем OSError отдельно с конкретным логированием
            # ВИПРАВЛЕНО: Обробляємо OSError окремо з конкретним логуванням
            logger.error(f"OS error during connection test / Ошибка ОС при тестировании / Помилка ОС при тестуванні: {e}")
            return False, f"OS error / Ошибка ОС / Помилка ОС: {e}"

    def upload(self, local_path: str) -> Tuple[bool, str]:
        """
        Upload file to WebDAV
        Загрузить файл на WebDAV
        Завантажити файл на WebDAV
        """
        if not REQUESTS_AVAILABLE:
            return False, "requests not installed"
        if not os.path.exists(local_path):
            return False, f"File not found / Файл не найден / Файл не знайдено: {local_path}"
        with self._lock:
            try:
                with open(local_path, "rb") as f:
                    data = f.read()
                r = requests.put(self.remote_url, data=data, auth=self._auth(),
                                 timeout=self.timeout, verify=self.verify_ssl,
                                 headers={"Content-Type": "application/octet-stream"})
                if r.status_code in (200, 201, 204):
                    kb = len(data) / 1024
                    msg = f"Uploaded {kb:.1f} KB → {self.remote_url}"
                    logger.info(msg)
                    return True, msg
                return False, f"HTTP {r.status_code}: {r.text[:100]}"
            except requests.exceptions.RequestException as e:
                return False, str(e)
            except (OSError, IOError, PermissionError) as e:
                # FIXED: Split into specific exception types
                # ИСПРАВЛЕНО: Разделено на конкретные типы исключений
                # ВИПРАВЛЕНО: Розділено на конкретні типи винятків
                logger.error(f"File operation error / Ошибка файловой операции / Помилка файлової операції: {e}")
                return False, f"File error / Ошибка файла / Помилка файлу: {e}"

    def download(self, local_path: str) -> Tuple[bool, str]:
        """
        Download file from WebDAV
        Скачать файл из WebDAV
        Завантажити файл з WebDAV
        """
        if not REQUESTS_AVAILABLE:
            return False, "requests not installed"
        with self._lock:
            try:
                r = requests.get(self.remote_url, auth=self._auth(), timeout=self.timeout,
                                 verify=self.verify_ssl, stream=True)
                if r.status_code == 404:
                    return False, "Remote file not found (not synced yet?) / Удалённый файл не найден (ещё не синхронизирован?) / Віддалений файл не знайдено (ще не синхронізовано?)"
                if r.status_code != 200:
                    return False, f"HTTP {r.status_code}"
                tmp = local_path + ".sync_tmp"
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(self.CHUNK):
                        if chunk:
                            f.write(chunk)
                if os.path.exists(local_path):
                    shutil.copy2(local_path, local_path + ".before_sync")
                shutil.move(tmp, local_path)
                kb = os.path.getsize(local_path) / 1024
                msg = f"Downloaded {kb:.1f} KB ← {self.remote_url}"
                logger.info(msg)
                return True, msg
            except requests.exceptions.RequestException as e:
                # FIXED: Handle RequestException separately
                # ИСПРАВЛЕНО: Обрабатываем RequestException отдельно
                # ВИПРАВЛЕНО: Обробляємо RequestException окремо
                self._cleanup_temp_file(local_path + ".sync_tmp")
                return False, str(e)
            except (OSError, IOError, PermissionError) as e:
                # FIXED: Split into specific exception types with better handling
                # ИСПРАВЛЕНО: Разделено на конкретные типы исключений с улучшенной обработкой
                # ВИПРАВЛЕНО: Розділено на конкретні типи винятків з покращеною обробкою
                logger.error(f"File operation error during download / Ошибка файловой операции при загрузке / Помилка файлової операції при завантаженні: {e}")
                self._cleanup_temp_file(local_path + ".sync_tmp")
                return False, f"File error / Ошибка файла / Помилка файлу: {e}"

    def _cleanup_temp_file(self, temp_path: str) -> None:
        """
        Clean up temporary file safely
        Безопасно удалить временный файл
        Безпечно видалити тимчасовий файл
        """
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except (OSError, PermissionError, FileNotFoundError) as e:
            # FIXED: Specific exception types instead of bare OSError
            # ИСПРАВЛЕНО: Конкретные типы исключений вместо голого OSError
            # ВИПРАВЛЕНО: Конкретні типи винятків замість голого OSError
            logger.debug(f"Failed to remove temp sync file / Не удалось удалить временный файл / Не вдалося видалити тимчасовий файл: {e}")

    def get_remote_info(self) -> Dict[str, Any]:
        """
        Get remote file information
        Получить информацию об удалённом файле
        Отримати інформацію про віддалений файл
        """
        if not REQUESTS_AVAILABLE:
            return {"status": "error", "error": "requests not installed"}
        try:
            r = requests.request("PROPFIND", self.remote_url, auth=self._auth(),
                                 timeout=self.timeout, verify=self.verify_ssl, 
                                 headers={"Depth": "0"})
            if r.status_code in (200, 207):
                return {"status": "found", "last_modified": r.headers.get("Last-Modified")}
            if r.status_code == 404:
                return {"status": "not_found"}
            return {"status": "error", "http_status": r.status_code}
        except requests.exceptions.RequestException as e:
            return {"status": "error", "error": str(e)}
        except OSError as e:
            # FIXED: Handle OSError separately
            # ИСПРАВЛЕНО: Обрабатываем OSError отдельно
            # ВИПРАВЛЕНО: Обробляємо OSError окремо
            logger.error(f"OS error getting remote info / Ошибка ОС при получении информации / Помилка ОС при отриманні інформації: {e}")
            return {"status": "error", "error": f"OS error / Ошибка ОС / Помилка ОС: {e}"}

    def sync(self, local_path: str, strategy: str = "upload") -> Tuple[bool, str]:
        """
        Sync with specified strategy
        Синхронизация с указанной стратегией
        Синхронізація з вказаною стратегією
        """
        if strategy == "upload":
            return self.upload(local_path)
        if strategy == "download":
            return self.download(local_path)
        if strategy == "newest":
            return self._sync_newest(local_path)
        return False, f"Unknown strategy / Неизвестная стратегия / Невідома стратегія: {strategy}"

    def _sync_newest(self, local_path: str) -> Tuple[bool, str]:
        """
        Sync with newest file strategy (timestamp based)
        Синхронизация по стратегии новейшего файла (на основе временных меток)
        Синхронізація за стратегією найновішого файлу (на основі часових міток)
        """
        info = self.get_remote_info()
        if info["status"] == "not_found":
            return self.upload(local_path)
        if info["status"] != "found":
            return False, f"Cannot determine remote status / Не удалось определить статус / Не вдалося визначити статус: {info}"
        
        # Check if local file exists
        local_exists = os.path.exists(local_path)
        if not local_exists:
            return self.download(local_path)
        
        local_mtime = os.path.getmtime(local_path)
        
        try:
            import email.utils
            # Parse remote timestamp safely
            remote_ts = email.utils.parsedate_to_datetime(info["last_modified"]).timestamp()
            if remote_ts > local_mtime + 5:  # Remote is newer (with 5 sec tolerance)
                return self.download(local_path)
            return self.upload(local_path)
        except (ValueError, TypeError, AttributeError) as e:
            # FIXED: Log the error before falling back to upload
            # ИСПРАВЛЕНО: Логируем ошибку перед откатом к загрузке
            # ВИПРАВЛЕНО: Логуємо помилку перед відкатом до завантаження
            logger.warning(f"Timestamp comparison failed, using upload strategy / Сравнение временных меток не удалось, используем загрузку / Порівняння часових міток не вдалося, використовуємо завантаження: {e}")
            return self.upload(local_path)


class NextcloudSync(WebDAVSync):
    """Nextcloud specific WebDAV sync / Специфичная для Nextcloud синхронизация / Специфічна для Nextcloud синхронізація"""
    
    def __init__(self, base_url: str, username: str, password: str, **kw):
        url = f"{base_url.rstrip('/')}/remote.php/dav/files/{username}/"
        super().__init__(url, username, password, **kw)


class YandexDiskSync(WebDAVSync):
    """Yandex Disk specific WebDAV sync / Специфичная для Yandex Disk синхронизация / Специфічна для Yandex Disk синхронізація"""
    
    def __init__(self, username: str, password: str, **kw):
        super().__init__("https://webdav.yandex.ru/", username, password, **kw)


def load_sync_config(path: str = None) -> Dict[str, Any]:
    """
    Load sync configuration from JSON file
    Загрузить конфигурацию синхронизации из JSON файла
    Завантажити конфігурацію синхронізації з JSON файлу
    """
    import json
    if path is None:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(base, ".securepass", "sync_config.json")
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        # FIXED: Added JSONDecodeError for better error handling
        # ИСПРАВЛЕНО: Добавлен JSONDecodeError для лучшей обработки ошибок
        # ВИПРАВЛЕНО: Додано JSONDecodeError для кращої обробки помилок
        logger.error(f"Failed to load sync config / Не удалось загрузить конфигурацию / Не вдалося завантажити конфігурацію: {e}")
        return {}


def save_sync_config(config: Dict[str, Any], path: str = None) -> bool:
    """
    Save sync configuration to JSON file
    Сохранить конфигурацию синхронизации в JSON файл
    Зберегти конфігурацію синхронізації в JSON файл
    """
    import json
    if path is None:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        d = os.path.join(base, ".securepass")
        try:
            os.makedirs(d, exist_ok=True)
        except (OSError, PermissionError) as e:
            # FIXED: Specific exception handling for directory creation
            # ИСПРАВЛЕНО: Конкретная обработка исключений при создании директории
            # ВИПРАВЛЕНО: Конкретна обробка винятків при створенні директорії
            logger.error(f"Failed to create config directory / Не удалось создать директорию конфигурации / Не вдалося створити директорію конфігурації: {e}")
            return False
        path = os.path.join(d, "sync_config.json")
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        if sys.platform != "win32":
            os.chmod(path, 0o600)
        return True
    except (OSError, ValueError, PermissionError) as e:
        # FIXED: Specific exception types with error logging
        # ИСПРАВЛЕНО: Конкретные типы исключений с логированием ошибок
        # ВИПРАВЛЕНО: Конкретні типи винятків з логуванням помилок
        logger.error(f"Failed to save sync config / Не удалось сохранить конфигурацию / Не вдалося зберегти конфігурацію: {e}")
        return False


def create_sync_from_config(config: Dict[str, Any]) -> Optional[WebDAVSync]:
    """
    Create WebDAV sync client from configuration dictionary
    Создать WebDAV клиент синхронизации из словаря конфигурации
    Створити WebDAV клієнт синхронізації зі словника конфігурації
    """
    url = config.get("url", "")
    username = config.get("username", "")
    password = config.get("password", "")
    
    if not url or not username:
        logger.warning("Sync config missing url or username / В конфигурации отсутствует url или username / У конфігурації відсутній url або username")
        return None
    
    provider = config.get("provider", "webdav")
    kw = dict(
        remote_filename=config.get("remote_filename", WebDAVSync.DEFAULT_REMOTE),
        timeout=int(config.get("timeout", 30)),
        verify_ssl=bool(config.get("verify_ssl", True)),
    )
    
    try:
        if provider == "nextcloud":
            return NextcloudSync(url, username, password, **kw)
        if provider == "yandex":
            return YandexDiskSync(username, password, **kw)
        return WebDAVSync(url, username, password, **kw)
    except (OSError, ValueError, requests.exceptions.RequestException) as e:
        # FIXED: Added exception handling for creation errors
        # ИСПРАВЛЕНО: Добавлена обработка ошибок при создании
        # ВИПРАВЛЕНО: Додано обробку помилок при створенні
        logger.error(f"Failed to create sync client / Не удалось создать клиент синхронизации / Не вдалося створити клієнт синхронізації: {e}")
        return None


__all__ = ["WebDAVSync", "NextcloudSync", "YandexDiskSync",
           "load_sync_config", "save_sync_config", "create_sync_from_config",
           "REQUESTS_AVAILABLE"]