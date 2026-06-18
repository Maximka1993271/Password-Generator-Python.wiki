<<<<<<< HEAD
"""
Helper functions and utilities with cross-platform support (Windows, Linux, macOS)
Вспомогательные функции и утилиты с кроссплатформенной поддержкой
Допоміжні функції та утиліти з кросплатформеною підтримкою

FIXED #EX: Replaced broad Exception with specific exceptions
Исправлено #EX: Заменены общие Exception на конкретные исключения
Виправлено #EX: Замінено загальні Exception на конкретні винятки
"""
import os
import sys
import platform
import ctypes
import subprocess
import shutil
import tkinter as tk
import threading
import time
from typing import Tuple, Dict, Any

_IS_WINDOWS = platform.system() == "Windows"
_IS_MACOS = platform.system() == "Darwin"
_IS_LINUX = platform.system() == "Linux"
_global_radius = 10

# Cache for sound file path
_SOUND_CACHE = None
_SOUND_CACHE_LOCK = threading.Lock()


# ==================== PLATFORM DETECTION ====================

def is_windows() -> bool:
    """Check if running on Windows / Проверить, запущено ли на Windows / Перевірити, чи запущено на Windows"""
    return _IS_WINDOWS


def is_macos() -> bool:
    """Check if running on macOS / Проверить, запущено ли на macOS / Перевірити, чи запущено на macOS"""
    return _IS_MACOS


def is_linux() -> bool:
    """Check if running on Linux / Проверить, запущено ли на Linux / Перевірити, чи запущено на Linux"""
    return _IS_LINUX


def get_platform() -> str:
    """Get platform name / Получить имя платформы / Отримати ім'я платформи"""
    if _IS_WINDOWS:
        return "windows"
    elif _IS_MACOS:
        return "macos"
    else:
        return "linux"


# ==================== RADIUS MANAGEMENT ====================

def get_global_radius() -> int:
    """Get global corner radius / Получить глобальный радиус скругления / Отримати глобальний радіус заокруглення"""
    return _global_radius


def set_global_radius(radius: int) -> None:
    """Set global corner radius / Установить глобальный радиус скругления / Встановити глобальний радіус заокруглення"""
    global _global_radius
    if radius < 0:
        radius = 0
    if radius > 50:
        radius = 50
    _global_radius = radius


# ==================== WINDOW CENTERING (Cross-platform) ====================

def center_screen(win: tk.Tk, width: int, height: int) -> None:
    """Center window on screen (works on all platforms)
    Центрировать окно на экране (работает на всех платформах)
    Центрувати вікно на екрані (працює на всіх платформах)"""
    try:
        screen_w = win.winfo_screenwidth()
        screen_h = win.winfo_screenheight()
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2)
        win.geometry(f"{width}x{height}+{x}+{y}")
    except (tk.TclError, AttributeError, RuntimeError) as e:
        print(f"[Helpers] Center screen error / Ошибка центрирования экрана / Помилка центрування екрану: {e}")
        try:
            win.geometry(f"{width}x{height}")
        except (tk.TclError, AttributeError):
            pass


def center_window_relative(parent, child, width: int, height: int) -> None:
    """Center child window relative to parent (cross-platform)
    Центрирует дочернее окно относительно родительского
    Центрує дочірнє вікно відносно батьківського"""
    try:
        parent.update_idletasks()

        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2

        screen_width = child.winfo_screenwidth()
        screen_height = child.winfo_screenheight()

        if x < 0:
            x = 10
        if y < 30:
            y = 30
        if x + width > screen_width:
            x = screen_width - width - 10
        if y + height > screen_height:
            y = screen_height - height - 10

        child.geometry(f"{width}x{height}+{x}+{y}")
    except (tk.TclError, AttributeError, RuntimeError) as e:
        print(f"[Helpers] Center relative error / Ошибка относительного центрирования / Помилка відносного центрування: {e}")
        center_screen(child, width, height)


# ==================== PATHS AND RESOURCES (Cross-platform) ====================

from utils.paths import get_base_dir


_resource_path_cache = {}
_resource_cache_lock = threading.Lock()


def get_resource_path(filename: str, force_recheck: bool = False) -> str:
    """
    Get path to resource file (works for PyInstaller on all platforms)
    With improved caching that invalidates when file is created.

    Получить путь к файлу ресурса (работает для PyInstaller на всех платформах)
    С улучшенным кэшированием, которое инвалидируется при создании файла.

    Отримати шлях до файлу ресурсу (працює для PyInstaller на всіх платформах)
    З покращеним кешуванням, яке інвалідується при створенні файлу.
    """
    if not force_recheck:
        with _resource_cache_lock:
            if filename in _resource_path_cache:
                cached_path = _resource_path_cache[filename]
                if os.path.exists(cached_path):
                    return cached_path
                del _resource_path_cache[filename]

    try:
        if hasattr(sys, '_MEIPASS'):
            base_dir = sys._MEIPASS
        else:
            base_dir = get_base_dir()

        possible_paths = [
            os.path.join(base_dir, filename),
            os.path.join(base_dir, 'Icons', filename),
            os.path.join(base_dir, 'Sounds', filename),
            os.path.join(base_dir, 'Resources', filename),
            os.path.join(os.getcwd(), filename),
            os.path.join(os.getcwd(), 'Icons', filename),
            os.path.join(os.getcwd(), 'Sounds', filename),
            os.path.join(os.getcwd(), 'Resources', filename),
        ]

        if hasattr(sys, '_MEIPASS'):
            parent_dir = os.path.dirname(base_dir)
            possible_paths.append(os.path.join(parent_dir, filename))
            possible_paths.append(os.path.join(parent_dir, 'Icons', filename))
            possible_paths.append(os.path.join(parent_dir, 'Sounds', filename))
            possible_paths.append(os.path.join(parent_dir, 'Resources', filename))

        for path in possible_paths:
            if os.path.exists(path) and os.path.isfile(path):
                with _resource_cache_lock:
                    _resource_path_cache[filename] = path
                return path

        result = os.path.join(base_dir, filename)
        with _resource_cache_lock:
            _resource_path_cache[filename] = result
        return result

    except (AttributeError, TypeError, OSError) as e:
        print(f"[Helpers] Resource path error / Ошибка пути к ресурсу / Помилка шляху до ресурсу: {e}")
        return filename


def clear_resource_cache() -> None:
    """Clear the resource path cache (useful during development)
    Очистить кэш путей к ресурсам (полезно во время разработки)
    Очистити кеш шляхів до ресурсів (корисно під час розробки)"""
    with _resource_cache_lock:
        _resource_path_cache.clear()
    print("[Helpers] Resource cache cleared / Кэш ресурсов очищен / Кеш ресурсів очищено")


# ==================== CROSS-PLATFORM SOUND ====================

def _get_sound_path() -> str:
    """Get sound file path with caching (cross-platform)
    Получить путь к звуковому файлу с кэшированием (кросс-платформенно)
    Отримати шлях до звукового файлу з кешуванням (кросплатформено)"""
    global _SOUND_CACHE

    with _SOUND_CACHE_LOCK:
        if _SOUND_CACHE is not None:
            return _SOUND_CACHE

        possible_paths = []
        base_dir = get_base_dir()

        # FIXED: New sound file name and path
        # Исправлено: Новое имя звукового файла и путь
        # Виправлено: Нова назва звукового файлу та шлях
        sound_filename = "Mouse Click.mp3"
        
        possible_paths.append(get_resource_path(sound_filename))
        possible_paths.append(os.path.join(base_dir, sound_filename))
        possible_paths.append(os.path.join(base_dir, "Sounds", sound_filename))
        possible_paths.append(os.path.join(base_dir, "Icons", sound_filename))
        possible_paths.append(os.path.join(base_dir, "Resources", sound_filename))
        possible_paths.append(os.path.join(os.getcwd(), sound_filename))
        possible_paths.append(os.path.join(os.getcwd(), "Sounds", sound_filename))

        if hasattr(sys, '_MEIPASS'):
            possible_paths.append(os.path.join(sys._MEIPASS, sound_filename))
            possible_paths.append(os.path.join(sys._MEIPASS, "Sounds", sound_filename))

        for path in possible_paths:
            if path and os.path.exists(path) and os.path.isfile(path):
                _SOUND_CACHE = path
                print(f"[Helpers] Sound file found: {path} / Звуковой файл найден: {path} / Звуковий файл знайдено: {path}")
                return path

        _SOUND_CACHE = ""
        print("[Helpers] Sound file not found in any location / Звуковой файл не найден / Звуковий файл не знайдено")
        return ""


def play_sound(sound_type: str = "click", sound_enabled: bool = True,
               base_path: str = None) -> None:
    """Play sound effect (cross-platform: Windows, macOS, Linux)
    Воспроизвести звуковой эффект (кросс-платформенно: Windows, macOS, Linux)
    Відтворити звуковий ефект (кросплатформено: Windows, macOS, Linux)"""
    if not sound_enabled:
        return

    file_path = _get_sound_path()
    if not file_path:
        return

    try:
        if _IS_WINDOWS:
            _play_sound_windows(file_path)
        elif _IS_MACOS:
            _play_sound_macos(file_path)
        else:
            _play_sound_linux(file_path)
    except (OSError, IOError, subprocess.SubprocessError, RuntimeError) as e:
        print(f"[Helpers] Play sound error / Ошибка воспроизведения звука / Помилка відтворення звуку: {e}")


def _play_sound_windows(file_path: str) -> None:
    """Play sound on Windows / Воспроизвести звук на Windows / Відтворити звук на Windows"""
    try:
        winmm = ctypes.windll.winmm
        alias = "app_click"

        winmm.mciSendStringW(f'close {alias}', None, 0, 0)

        result = winmm.mciSendStringW(
            f'open "{file_path}" type mpegvideo alias {alias}',
            None, 0, 0
        )

        if result == 0:
            winmm.mciSendStringW(f'play {alias} from 0', None, 0, 0)

            def close_sound():
                try:
                    winmm.mciSendStringW(f'close {alias}', None, 0, 0)
                except (AttributeError, OSError, TypeError):
                    pass

            threading.Timer(1.0, close_sound).start()

    except (AttributeError, OSError, TypeError, ValueError) as e:
        print(f"[Helpers] Windows sound error / Ошибка звука Windows / Помилка звуку Windows: {e}")


_ALLOWED_SOUND_EXTENSIONS = frozenset({".mp3", ".wav", ".ogg", ".aac", ".m4a", ".flac"})

def _validate_sound_path(file_path: str) -> bool:
    """Ensure file_path is a real file with allowed audio extension (prevents subprocess injection)."""
    if not file_path or not isinstance(file_path, str):
        return False
    import pathlib
    p = pathlib.Path(file_path)
    return (
        p.is_file()
        and not p.is_symlink()
        and p.suffix.lower() in _ALLOWED_SOUND_EXTENSIONS
        and ".." not in p.parts           # no path traversal
    )


def _play_sound_macos(file_path: str) -> None:
    """Play sound on macOS using afplay
    Воспроизвести звук на macOS с помощью afplay
    Відтворити звук на macOS за допомогою afplay"""
    try:
        if shutil.which("afplay"):
            subprocess.Popen(
                ["afplay", file_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
    except (OSError, subprocess.SubprocessError, FileNotFoundError) as e:
        print(f"[Helpers] macOS sound error / Ошибка звука macOS / Помилка звуку macOS: {e}")


def _play_sound_linux(file_path: str) -> None:
    """Play sound on Linux using available players
    Воспроизвести звук на Linux с помощью доступных проигрывателей
    Відтворити звук на Linux за допомогою доступних програвачів"""
    try:
        if shutil.which("mpg123"):
            subprocess.Popen(
                ["mpg123", "-q", file_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
        elif shutil.which("ffplay"):
            subprocess.Popen(
                ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", file_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
        elif shutil.which("paplay"):
            subprocess.Popen(
                ["paplay", file_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
        elif shutil.which("aplay"):
            subprocess.Popen(
                ["aplay", file_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
    except (OSError, subprocess.SubprocessError, FileNotFoundError) as e:
        print(f"[Helpers] Linux sound error / Ошибка звука Linux / Помилка звуку Linux: {e}")


# ==================== CROSS-PLATFORM WINDOW ROUNDING ====================

def apply_window_rounding(window) -> None:
    """Apply rounded corners (Windows only, no effect on other platforms)
    Применить скруглённые углы (только Windows, не влияет на другие платформы)
    Застосувати заокруглені кути (тільки Windows, не впливає на інші платформи)"""
    if not _IS_WINDOWS:
        return
    try:
        window.update()
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
        if not hwnd:
            hwnd = ctypes.windll.user32.GetAncestor(window.winfo_id(), 2)
        DWMWA_WINDOW_CORNER_PREFERENCE = 33
        DWMWCP_ROUND = 2
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd,
            DWMWA_WINDOW_CORNER_PREFERENCE,
            ctypes.byref(ctypes.c_int(DWMWCP_ROUND)),
            ctypes.sizeof(ctypes.c_int(DWMWCP_ROUND))
        )
    except (AttributeError, OSError, TypeError, ValueError, tk.TclError) as e:
        print(f"[Helpers] Window rounding error / Ошибка скругления окна / Помилка заокруглення вікна: {e}")


def set_window_icon(window, icon_path: str = None) -> None:
    """Set window icon (cross-platform)
    Установить иконку окна (кросс-платформенно)
    Встановити іконку вікна (кросплатформено)"""
    if icon_path is None:
        icon_path = get_resource_path("icon.ico")

    if not os.path.exists(icon_path):
        alt_paths = [
            os.path.join(get_base_dir(), "Icons", "icon.ico"),
            os.path.join(get_base_dir(), "resources", "icon.ico"),
            os.path.join(get_base_dir(), "icon.ico"),
            os.path.join(os.getcwd(), "Icons", "icon.ico"),
            os.path.join(os.getcwd(), "icon.ico"),
            "icon.ico"
        ]
        for path in alt_paths:
            if os.path.exists(path):
                icon_path = path
                break
        else:
            return

    try:
        if _IS_WINDOWS:
            window.iconbitmap(icon_path)
        else:
            try:
                from PIL import Image, ImageTk
                img = Image.open(icon_path)
                if img.width > 256 or img.height > 256:
                    img.thumbnail((256, 256), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                window.iconphoto(True, photo)
                if hasattr(window, '_icon_image'):
                    window._icon_image = photo
                else:
                    window._icon_image = photo
            except ImportError:
                try:
                    img = tk.PhotoImage(file=icon_path)
                    window.iconphoto(True, img)
                    if hasattr(window, '_icon_image'):
                        window._icon_image = img
                    else:
                        window._icon_image = img
                except (tk.TclError, AttributeError) as e:
                    print(f"[Helpers] Icon photo error / Ошибка фото иконки / Помилка фото іконки: {e}")
    except (tk.TclError, AttributeError, OSError, IOError) as e:
        print(f"[Helpers] Set window icon error / Ошибка установки иконки окна / Помилка встановлення іконки вікна: {e}")


# ==================== LINUX/MACOS SPECIFIC FUNCTIONS ====================

def get_system_scaling() -> float:
    """Get system recommended scaling factor (Linux/macOS)
    Получить рекомендуемый системой коэффициент масштабирования (Linux/macOS)
    Отримати рекомендований системою коефіцієнт масштабування (Linux/macOS)"""
    if _IS_WINDOWS:
        return 1.0

    try:
        if _IS_MACOS:
            result = subprocess.run(
                ['system_profiler', 'SPDisplaysDataType'],
                capture_output=True, text=True, timeout=2
            )
            if 'Resolution' in result.stdout:
                import re
                match = re.search(r'Resolution: (\d+) x', result.stdout)
                if match:
                    width = int(match.group(1))
                    if width >= 3840:
                        return 2.0
                    elif width >= 2560:
                        return 1.5
                    elif width >= 1920:
                        return 1.25

        elif _IS_LINUX:
            result = subprocess.run(
                ['xdpyinfo'],
                capture_output=True, text=True, timeout=2
            )
            if result.returncode == 0:
                import re
                dimensions_line = next(
                    (line for line in result.stdout.splitlines() if 'dimensions:' in line),
                    result.stdout
                )
                match = re.search(r'(\d+)x(\d+)', dimensions_line)
                if match:
                    width = int(match.group(1))
                    if width >= 3840:
                        return 2.0
                    elif width >= 2560:
                        return 1.5
                    elif width >= 1920:
                        return 1.25
    except (subprocess.SubprocessError, FileNotFoundError, TimeoutError, OSError, AttributeError) as e:
        print(f"[Helpers] Scaling detection error / Ошибка определения масштаба / Помилка визначення масштабу: {e}")

    try:
        gdk_scale = os.environ.get('GDK_SCALE', '1')
        scale = float(gdk_scale)
        if scale > 0:
            return scale
    except (ValueError, TypeError) as e:
        print(f"[Helpers] GDK scale error / Ошибка масштаба GDK / Помилка масштабу GDK: {e}")

    return 1.0


def get_linux_desktop_environment() -> str:
    """Get Linux desktop environment name
    Получить имя окружения рабочего стола Linux
    Отримати ім'я середовища робочого столу Linux"""
    if not _IS_LINUX:
        return "unknown"

    de = os.environ.get('XDG_CURRENT_DESKTOP', '')
    if de:
        return de.lower()

    de = os.environ.get('DESKTOP_SESSION', '')
    if de:
        return de.lower()

    return "unknown"


def is_wayland() -> bool:
    """Check if running under Wayland (Linux)
    Проверить, запущено ли под Wayland (Linux)
    Перевірити, чи запущено під Wayland (Linux)"""
    if not _IS_LINUX:
        return False

    xdg_session_type = os.environ.get('XDG_SESSION_TYPE', '').lower()
    if xdg_session_type == 'wayland':
        return True

    wayland_display = os.environ.get('WAYLAND_DISPLAY', '')
    if wayland_display:
        return True

    return False


def apply_linux_theme(window) -> None:
    """Apply Linux-specific theme optimizations
    Применить специфичные для Linux оптимизации темы
    Застосувати специфічні для Linux оптимізації теми"""
    if not _IS_LINUX:
        return

    try:
        window.attributes('-type', 'dialog')

        if is_wayland():
            try:
                window.attributes('-type', 'normal')
            except (tk.TclError, AttributeError):
                pass

        de = get_linux_desktop_environment()
        try:
            import customtkinter as ctk
            if 'gnome' in de or 'unity' in de:
                ctk.set_widget_scaling(1.05)
            elif 'kde' in de or 'plasma' in de:
                ctk.set_widget_scaling(1.0)
            else:
                ctk.set_widget_scaling(1.05)

            scaling = get_system_scaling()
            if scaling > 1.0:
                ctk.set_widget_scaling(scaling * 0.95)
        except ImportError:
            pass

    except (tk.TclError, AttributeError, RuntimeError) as e:
        print(f"[Helpers] Linux theme error / Ошибка темы Linux / Помилка теми Linux: {e}")


def apply_macos_theme(window) -> None:
    """Apply macOS-specific theme optimizations
    Применить специфичные для macOS оптимизации темы
    Застосувати специфічні для macOS оптимізації теми"""
    if not _IS_MACOS:
        return

    try:
        import customtkinter as ctk
        scaling = get_system_scaling()
        if scaling > 1.0:
            ctk.set_widget_scaling(scaling)
            ctk.set_window_scaling(scaling)
    except (ImportError, AttributeError, RuntimeError) as e:
        print(f"[Helpers] macOS theme error / Ошибка темы macOS / Помилка теми macOS: {e}")


# ==================== SYSTEM FUNCTIONS (Cross-platform) ====================

def get_screen_size() -> Tuple[int, int]:
    """Get screen size (width, height) - cross-platform
    Получить размер экрана (ширина, высота) - кросс-платформенно
    Отримати розмір екрану (ширина, висота) - кросплатформено"""
    try:
        root = tk.Tk()
        root.withdraw()
        width = root.winfo_screenwidth()
        height = root.winfo_screenheight()
        root.destroy()
        return (width, height)
    except (tk.TclError, RuntimeError, AttributeError) as e:
        print(f"[Helpers] Get screen size error / Ошибка получения размера экрана / Помилка отримання розміру екрану: {e}")
        return (1920, 1080)


def is_admin() -> bool:
    """Check if running as administrator (Windows only)
    Проверить, запущено ли от имени администратора (только Windows)
    Перевірити, чи запущено від імені адміністратора (тільки Windows)"""
    if not _IS_WINDOWS:
        return False
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except (AttributeError, OSError, TypeError) as e:
        print(f"[Helpers] Admin check error / Ошибка проверки администратора / Помилка перевірки адміністратора: {e}")
        return False


def get_platform_info() -> Dict[str, Any]:
    """Get detailed platform information (cross-platform)
    Получить детальную информацию о платформе (кросс-платформенно)
    Отримати детальну інформацію про платформу (кросплатформено)"""
    info = {
        'system': platform.system(),
        'release': platform.release(),
        'version': platform.version(),
        'machine': platform.machine(),
        'processor': platform.processor(),
        'python_version': sys.version,
        'is_admin': is_admin() if _IS_WINDOWS else False,
        'is_64bit': sys.maxsize > 2**32,
    }

    if _IS_LINUX:
        info['desktop_environment'] = get_linux_desktop_environment()
        info['is_wayland'] = is_wayland()
        info['scaling'] = get_system_scaling()
    elif _IS_MACOS:
        info['scaling'] = get_system_scaling()
    elif _IS_WINDOWS:
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
            info['windows_version'] = winreg.QueryValueEx(key, "ProductName")[0]
            winreg.CloseKey(key)
        except (ImportError, OSError, WindowsError, TypeError) as e:
            print(f"[Helpers] Windows version detection error / Ошибка определения версии Windows / Помилка визначення версії Windows: {e}")

    return info


# ==================== HELPER UTILITIES ====================

def format_time(seconds: int) -> str:
    """Format seconds into human readable string
    Форматировать секунды в человекочитаемую строку
    Форматувати секунди в читабельний рядок"""
    if seconds < 0:
        return "0 сек / 0 sec"
    elif seconds < 60:
        return f"{seconds} сек / sec"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes} мин / min"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours} ч / h"
    else:
        days = seconds // 86400
        return f"{days} дн / d"


def truncate_string(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """Truncate string to max length
    Обрезать строку до максимальной длины
    Обрізати рядок до максимальної довжини"""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def is_valid_filename(filename: str) -> bool:
    """Check if filename is valid (cross-platform)
    Проверить, является ли имя файла допустимым (кросс-платформенно)
    Перевірити, чи є ім'я файлу допустимим (кросплатформено)"""
    if not filename:
        return False
    invalid_chars = '<>:"/\\|?*'
    return not any(c in invalid_chars for c in filename)


def ensure_dir(path: str) -> bool:
    """Ensure directory exists, create if not (cross-platform)
    Убедиться, что директория существует, создать если нет (кросс-платформенно)
    Переконатися, що директорія існує, створити якщо ні (кросплатформено)"""
    try:
        os.makedirs(path, exist_ok=True)
        if not _IS_WINDOWS:
            os.chmod(path, 0o700)
        return True
    except (PermissionError, OSError, IOError) as e:
        print(f"[Helpers] Failed to create directory {path}: {e} / Не удалось создать директорию {path} / Не вдалося створити директорію {path}")
        return False


def get_file_size_mb(file_path: str) -> float:
    """Get file size in megabytes
    Получить размер файла в мегабайтах
    Отримати розмір файлу в мегабайтах"""
    try:
        size = os.path.getsize(file_path)
        return size / (1024 * 1024)
    except (OSError, IOError, PermissionError) as e:
        print(f"[Helpers] File size error / Ошибка размера файла / Помилка розміру файлу: {e}")
        return 0.0


def safe_remove_file(file_path: str, max_attempts: int = 3) -> bool:
    """Safely remove file with retries (cross-platform)
    Безопасно удалить файл с повторными попытками (кросс-платформенно)
    Безпечно видалити файл з повторними спробами (кросплатформено)"""
    for attempt in range(max_attempts):
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
            return True
        except (PermissionError, OSError, IOError) as e:
            if attempt == max_attempts - 1:
                print(f"[Helpers] Failed to remove file {file_path}: {e} / Не удалось удалить файл {file_path} / Не вдалося видалити файл {file_path}")
                return False
            time.sleep(0.1 * (attempt + 1))
    return False


__all__ = [
    'get_global_radius',
    'set_global_radius',
    'center_screen',
    'center_window_relative',
    'get_resource_path',
    'clear_resource_cache',
    'play_sound',
    'is_windows',
    'is_macos',
    'is_linux',
    'get_platform',
    'apply_window_rounding',
    'set_window_icon',
    'get_screen_size',
    'is_admin',
    'get_platform_info',
    'get_system_scaling',
    'get_linux_desktop_environment',
    'is_wayland',
    'apply_linux_theme',
    'apply_macos_theme',
    'format_time',
    'truncate_string',
    'is_valid_filename',
    'ensure_dir',
    'get_file_size_mb',
    'safe_remove_file',
    'get_base_dir',
=======
"""
Helper functions and utilities with cross-platform support (Windows, Linux, macOS)
Вспомогательные функции и утилиты с кроссплатформенной поддержкой
Допоміжні функції та утиліти з кросплатформеною підтримкою

FIXED #EX: Replaced broad Exception with specific exceptions
Исправлено #EX: Заменены общие Exception на конкретные исключения
Виправлено #EX: Замінено загальні Exception на конкретні винятки
"""
import os
import sys
import math
import platform
import ctypes
import subprocess
import shutil
import tkinter as tk
import threading
import time
from typing import Optional, Tuple, Dict, Any, List
from functools import lru_cache

_IS_WINDOWS = platform.system() == "Windows"
_IS_MACOS = platform.system() == "Darwin"
_IS_LINUX = platform.system() == "Linux"
_global_radius = 10

# Cache for sound file path
_SOUND_CACHE = None
_SOUND_CACHE_LOCK = threading.Lock()


# ==================== PLATFORM DETECTION ====================

def is_windows() -> bool:
    """Check if running on Windows / Проверить, запущено ли на Windows / Перевірити, чи запущено на Windows"""
    return _IS_WINDOWS


def is_macos() -> bool:
    """Check if running on macOS / Проверить, запущено ли на macOS / Перевірити, чи запущено на macOS"""
    return _IS_MACOS


def is_linux() -> bool:
    """Check if running on Linux / Проверить, запущено ли на Linux / Перевірити, чи запущено на Linux"""
    return _IS_LINUX


def get_platform() -> str:
    """Get platform name / Получить имя платформы / Отримати ім'я платформи"""
    if _IS_WINDOWS:
        return "windows"
    elif _IS_MACOS:
        return "macos"
    else:
        return "linux"


# ==================== RADIUS MANAGEMENT ====================

def get_global_radius() -> int:
    """Get global corner radius / Получить глобальный радиус скругления / Отримати глобальний радіус заокруглення"""
    return _global_radius


def set_global_radius(radius: int) -> None:
    """Set global corner radius / Установить глобальный радиус скругления / Встановити глобальний радіус заокруглення"""
    global _global_radius
    if radius < 0:
        radius = 0
    if radius > 50:
        radius = 50
    _global_radius = radius


# ==================== WINDOW CENTERING (Cross-platform) ====================

def center_screen(win: tk.Tk, width: int, height: int) -> None:
    """Center window on screen (works on all platforms)
    Центрировать окно на экране (работает на всех платформах)
    Центрувати вікно на екрані (працює на всіх платформах)"""
    try:
        screen_w = win.winfo_screenwidth()
        screen_h = win.winfo_screenheight()
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2)
        win.geometry(f"{width}x{height}+{x}+{y}")
    except (tk.TclError, AttributeError, RuntimeError) as e:
        print(f"[Helpers] Center screen error / Ошибка центрирования экрана / Помилка центрування екрану: {e}")
        try:
            win.geometry(f"{width}x{height}")
        except (tk.TclError, AttributeError):
            pass


def center_window_relative(parent, child, width: int, height: int) -> None:
    """Center child window relative to parent (cross-platform)
    Центрирует дочернее окно относительно родительского
    Центрує дочірнє вікно відносно батьківського"""
    try:
        parent.update_idletasks()

        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2

        screen_width = child.winfo_screenwidth()
        screen_height = child.winfo_screenheight()

        if x < 0:
            x = 10
        if y < 30:
            y = 30
        if x + width > screen_width:
            x = screen_width - width - 10
        if y + height > screen_height:
            y = screen_height - height - 10

        child.geometry(f"{width}x{height}+{x}+{y}")
    except (tk.TclError, AttributeError, RuntimeError) as e:
        print(f"[Helpers] Center relative error / Ошибка относительного центрирования / Помилка відносного центрування: {e}")
        center_screen(child, width, height)


# ==================== PATHS AND RESOURCES (Cross-platform) ====================

from utils.paths import get_base_dir


_resource_path_cache = {}
_resource_cache_lock = threading.Lock()


def get_resource_path(filename: str, force_recheck: bool = False) -> str:
    """
    Get path to resource file (works for PyInstaller on all platforms)
    With improved caching that invalidates when file is created.

    Получить путь к файлу ресурса (работает для PyInstaller на всех платформах)
    С улучшенным кэшированием, которое инвалидируется при создании файла.

    Отримати шлях до файлу ресурсу (працює для PyInstaller на всіх платформах)
    З покращеним кешуванням, яке інвалідується при створенні файлу.
    """
    global _resource_path_cache

    if not force_recheck:
        with _resource_cache_lock:
            if filename in _resource_path_cache:
                cached_path = _resource_path_cache[filename]
                if os.path.exists(cached_path):
                    return cached_path
                del _resource_path_cache[filename]

    try:
        if hasattr(sys, '_MEIPASS'):
            base_dir = sys._MEIPASS
        else:
            base_dir = get_base_dir()

        possible_paths = [
            os.path.join(base_dir, filename),
            os.path.join(base_dir, 'Icons', filename),
            os.path.join(base_dir, 'Sounds', filename),
            os.path.join(base_dir, 'Resources', filename),
            os.path.join(os.getcwd(), filename),
            os.path.join(os.getcwd(), 'Icons', filename),
            os.path.join(os.getcwd(), 'Sounds', filename),
            os.path.join(os.getcwd(), 'Resources', filename),
        ]

        if hasattr(sys, '_MEIPASS'):
            parent_dir = os.path.dirname(base_dir)
            possible_paths.append(os.path.join(parent_dir, filename))
            possible_paths.append(os.path.join(parent_dir, 'Icons', filename))
            possible_paths.append(os.path.join(parent_dir, 'Sounds', filename))
            possible_paths.append(os.path.join(parent_dir, 'Resources', filename))

        for path in possible_paths:
            if os.path.exists(path) and os.path.isfile(path):
                with _resource_cache_lock:
                    _resource_path_cache[filename] = path
                return path

        result = os.path.join(base_dir, filename)
        with _resource_cache_lock:
            _resource_path_cache[filename] = result
        return result

    except (AttributeError, TypeError, OSError) as e:
        print(f"[Helpers] Resource path error / Ошибка пути к ресурсу / Помилка шляху до ресурсу: {e}")
        return filename


def clear_resource_cache() -> None:
    """Clear the resource path cache (useful during development)
    Очистить кэш путей к ресурсам (полезно во время разработки)
    Очистити кеш шляхів до ресурсів (корисно під час розробки)"""
    global _resource_path_cache
    with _resource_cache_lock:
        _resource_path_cache.clear()
    print("[Helpers] Resource cache cleared / Кэш ресурсов очищен / Кеш ресурсів очищено")


# ==================== CROSS-PLATFORM SOUND ====================

def _get_sound_path() -> str:
    """Get sound file path with caching (cross-platform)
    Получить путь к звуковому файлу с кэшированием (кросс-платформенно)
    Отримати шлях до звукового файлу з кешуванням (кросплатформено)"""
    global _SOUND_CACHE

    with _SOUND_CACHE_LOCK:
        if _SOUND_CACHE is not None:
            return _SOUND_CACHE

        possible_paths = []
        base_dir = get_base_dir()

        # FIXED: New sound file name and path
        # Исправлено: Новое имя звукового файла и путь
        # Виправлено: Нова назва звукового файлу та шлях
        sound_filename = "Mouse Click.mp3"
        
        possible_paths.append(get_resource_path(sound_filename))
        possible_paths.append(os.path.join(base_dir, sound_filename))
        possible_paths.append(os.path.join(base_dir, "Sounds", sound_filename))
        possible_paths.append(os.path.join(base_dir, "Icons", sound_filename))
        possible_paths.append(os.path.join(base_dir, "Resources", sound_filename))
        possible_paths.append(os.path.join(os.getcwd(), sound_filename))
        possible_paths.append(os.path.join(os.getcwd(), "Sounds", sound_filename))

        if hasattr(sys, '_MEIPASS'):
            possible_paths.append(os.path.join(sys._MEIPASS, sound_filename))
            possible_paths.append(os.path.join(sys._MEIPASS, "Sounds", sound_filename))

        for path in possible_paths:
            if path and os.path.exists(path) and os.path.isfile(path):
                _SOUND_CACHE = path
                print(f"[Helpers] Sound file found: {path} / Звуковой файл найден: {path} / Звуковий файл знайдено: {path}")
                return path

        _SOUND_CACHE = ""
        print("[Helpers] Sound file not found in any location / Звуковой файл не найден / Звуковий файл не знайдено")
        return ""


def play_sound(sound_type: str = "click", sound_enabled: bool = True,
               base_path: str = None) -> None:
    """Play sound effect (cross-platform: Windows, macOS, Linux)
    Воспроизвести звуковой эффект (кросс-платформенно: Windows, macOS, Linux)
    Відтворити звуковий ефект (кросплатформено: Windows, macOS, Linux)"""
    if not sound_enabled:
        return

    file_path = _get_sound_path()
    if not file_path:
        return

    try:
        if _IS_WINDOWS:
            _play_sound_windows(file_path)
        elif _IS_MACOS:
            _play_sound_macos(file_path)
        else:
            _play_sound_linux(file_path)
    except (OSError, IOError, subprocess.SubprocessError, RuntimeError) as e:
        print(f"[Helpers] Play sound error / Ошибка воспроизведения звука / Помилка відтворення звуку: {e}")


def _play_sound_windows(file_path: str) -> None:
    """Play sound on Windows / Воспроизвести звук на Windows / Відтворити звук на Windows"""
    try:
        winmm = ctypes.windll.winmm
        alias = "app_click"

        winmm.mciSendStringW(f'close {alias}', None, 0, 0)

        result = winmm.mciSendStringW(
            f'open "{file_path}" type mpegvideo alias {alias}',
            None, 0, 0
        )

        if result == 0:
            winmm.mciSendStringW(f'play {alias} from 0', None, 0, 0)

            def close_sound():
                try:
                    winmm.mciSendStringW(f'close {alias}', None, 0, 0)
                except (AttributeError, OSError, TypeError):
                    pass

            threading.Timer(1.0, close_sound).start()

    except (AttributeError, OSError, TypeError, ValueError) as e:
        print(f"[Helpers] Windows sound error / Ошибка звука Windows / Помилка звуку Windows: {e}")


def _play_sound_macos(file_path: str) -> None:
    """Play sound on macOS using afplay
    Воспроизвести звук на macOS с помощью afplay
    Відтворити звук на macOS за допомогою afplay"""
    try:
        if shutil.which("afplay"):
            subprocess.Popen(
                ["afplay", file_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
    except (OSError, subprocess.SubprocessError, FileNotFoundError) as e:
        print(f"[Helpers] macOS sound error / Ошибка звука macOS / Помилка звуку macOS: {e}")


def _play_sound_linux(file_path: str) -> None:
    """Play sound on Linux using available players
    Воспроизвести звук на Linux с помощью доступных проигрывателей
    Відтворити звук на Linux за допомогою доступних програвачів"""
    try:
        if shutil.which("mpg123"):
            subprocess.Popen(
                ["mpg123", "-q", file_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
        elif shutil.which("ffplay"):
            subprocess.Popen(
                ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", file_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
        elif shutil.which("paplay"):
            subprocess.Popen(
                ["paplay", file_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
        elif shutil.which("aplay"):
            subprocess.Popen(
                ["aplay", file_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )
    except (OSError, subprocess.SubprocessError, FileNotFoundError) as e:
        print(f"[Helpers] Linux sound error / Ошибка звука Linux / Помилка звуку Linux: {e}")


# ==================== CROSS-PLATFORM WINDOW ROUNDING ====================

def apply_window_rounding(window) -> None:
    """Apply rounded corners (Windows only, no effect on other platforms)
    Применить скруглённые углы (только Windows, не влияет на другие платформы)
    Застосувати заокруглені кути (тільки Windows, не впливає на інші платформи)"""
    if not _IS_WINDOWS:
        return
    try:
        window.update()
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
        if not hwnd:
            hwnd = ctypes.windll.user32.GetAncestor(window.winfo_id(), 2)
        DWMWA_WINDOW_CORNER_PREFERENCE = 33
        DWMWCP_ROUND = 2
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd,
            DWMWA_WINDOW_CORNER_PREFERENCE,
            ctypes.byref(ctypes.c_int(DWMWCP_ROUND)),
            ctypes.sizeof(ctypes.c_int(DWMWCP_ROUND))
        )
    except (AttributeError, OSError, TypeError, ValueError, tk.TclError) as e:
        print(f"[Helpers] Window rounding error / Ошибка скругления окна / Помилка заокруглення вікна: {e}")


def set_window_icon(window, icon_path: str = None) -> None:
    """Set window icon (cross-platform)
    Установить иконку окна (кросс-платформенно)
    Встановити іконку вікна (кросплатформено)"""
    if icon_path is None:
        icon_path = get_resource_path("icon.ico")

    if not os.path.exists(icon_path):
        alt_paths = [
            os.path.join(get_base_dir(), "Icons", "icon.ico"),
            os.path.join(get_base_dir(), "resources", "icon.ico"),
            os.path.join(get_base_dir(), "icon.ico"),
            os.path.join(os.getcwd(), "Icons", "icon.ico"),
            os.path.join(os.getcwd(), "icon.ico"),
            "icon.ico"
        ]
        for path in alt_paths:
            if os.path.exists(path):
                icon_path = path
                break
        else:
            return

    try:
        if _IS_WINDOWS:
            window.iconbitmap(icon_path)
        else:
            try:
                from PIL import Image, ImageTk
                img = Image.open(icon_path)
                if img.width > 256 or img.height > 256:
                    img.thumbnail((256, 256), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                window.iconphoto(True, photo)
                if hasattr(window, '_icon_image'):
                    window._icon_image = photo
                else:
                    window._icon_image = photo
            except ImportError:
                try:
                    img = tk.PhotoImage(file=icon_path)
                    window.iconphoto(True, img)
                    if hasattr(window, '_icon_image'):
                        window._icon_image = img
                    else:
                        window._icon_image = img
                except (tk.TclError, AttributeError) as e:
                    print(f"[Helpers] Icon photo error / Ошибка фото иконки / Помилка фото іконки: {e}")
    except (tk.TclError, AttributeError, OSError, IOError) as e:
        print(f"[Helpers] Set window icon error / Ошибка установки иконки окна / Помилка встановлення іконки вікна: {e}")


# ==================== LINUX/MACOS SPECIFIC FUNCTIONS ====================

def get_system_scaling() -> float:
    """Get system recommended scaling factor (Linux/macOS)
    Получить рекомендуемый системой коэффициент масштабирования (Linux/macOS)
    Отримати рекомендований системою коефіцієнт масштабування (Linux/macOS)"""
    if _IS_WINDOWS:
        return 1.0

    try:
        if _IS_MACOS:
            result = subprocess.run(
                ['system_profiler', 'SPDisplaysDataType'],
                capture_output=True, text=True, timeout=2
            )
            if 'Resolution' in result.stdout:
                import re
                match = re.search(r'Resolution: (\d+) x', result.stdout)
                if match:
                    width = int(match.group(1))
                    if width >= 3840:
                        return 2.0
                    elif width >= 2560:
                        return 1.5
                    elif width >= 1920:
                        return 1.25

        elif _IS_LINUX:
            result = subprocess.run(
                ['xdpyinfo'],
                capture_output=True, text=True, timeout=2
            )
            if result.returncode == 0:
                import re
                dimensions_line = next(
                    (line for line in result.stdout.splitlines() if 'dimensions:' in line),
                    result.stdout
                )
                match = re.search(r'(\d+)x(\d+)', dimensions_line)
                if match:
                    width = int(match.group(1))
                    if width >= 3840:
                        return 2.0
                    elif width >= 2560:
                        return 1.5
                    elif width >= 1920:
                        return 1.25
    except (subprocess.SubprocessError, FileNotFoundError, TimeoutError, OSError, AttributeError) as e:
        print(f"[Helpers] Scaling detection error / Ошибка определения масштаба / Помилка визначення масштабу: {e}")

    try:
        gdk_scale = os.environ.get('GDK_SCALE', '1')
        scale = float(gdk_scale)
        if scale > 0:
            return scale
    except (ValueError, TypeError) as e:
        print(f"[Helpers] GDK scale error / Ошибка масштаба GDK / Помилка масштабу GDK: {e}")

    return 1.0


def get_linux_desktop_environment() -> str:
    """Get Linux desktop environment name
    Получить имя окружения рабочего стола Linux
    Отримати ім'я середовища робочого столу Linux"""
    if not _IS_LINUX:
        return "unknown"

    de = os.environ.get('XDG_CURRENT_DESKTOP', '')
    if de:
        return de.lower()

    de = os.environ.get('DESKTOP_SESSION', '')
    if de:
        return de.lower()

    return "unknown"


def is_wayland() -> bool:
    """Check if running under Wayland (Linux)
    Проверить, запущено ли под Wayland (Linux)
    Перевірити, чи запущено під Wayland (Linux)"""
    if not _IS_LINUX:
        return False

    xdg_session_type = os.environ.get('XDG_SESSION_TYPE', '').lower()
    if xdg_session_type == 'wayland':
        return True

    wayland_display = os.environ.get('WAYLAND_DISPLAY', '')
    if wayland_display:
        return True

    return False


def apply_linux_theme(window) -> None:
    """Apply Linux-specific theme optimizations
    Применить специфичные для Linux оптимизации темы
    Застосувати специфічні для Linux оптимізації теми"""
    if not _IS_LINUX:
        return

    try:
        window.attributes('-type', 'dialog')

        if is_wayland():
            try:
                window.attributes('-type', 'normal')
            except (tk.TclError, AttributeError):
                pass

        de = get_linux_desktop_environment()
        try:
            import customtkinter as ctk
            if 'gnome' in de or 'unity' in de:
                ctk.set_widget_scaling(1.05)
            elif 'kde' in de or 'plasma' in de:
                ctk.set_widget_scaling(1.0)
            else:
                ctk.set_widget_scaling(1.05)

            scaling = get_system_scaling()
            if scaling > 1.0:
                ctk.set_widget_scaling(scaling * 0.95)
        except ImportError:
            pass

    except (tk.TclError, AttributeError, RuntimeError) as e:
        print(f"[Helpers] Linux theme error / Ошибка темы Linux / Помилка теми Linux: {e}")


def apply_macos_theme(window) -> None:
    """Apply macOS-specific theme optimizations
    Применить специфичные для macOS оптимизации темы
    Застосувати специфічні для macOS оптимізації теми"""
    if not _IS_MACOS:
        return

    try:
        import customtkinter as ctk
        scaling = get_system_scaling()
        if scaling > 1.0:
            ctk.set_widget_scaling(scaling)
            ctk.set_window_scaling(scaling)
    except (ImportError, AttributeError, RuntimeError) as e:
        print(f"[Helpers] macOS theme error / Ошибка темы macOS / Помилка теми macOS: {e}")


# ==================== SYSTEM FUNCTIONS (Cross-platform) ====================

def get_screen_size() -> Tuple[int, int]:
    """Get screen size (width, height) - cross-platform
    Получить размер экрана (ширина, высота) - кросс-платформенно
    Отримати розмір екрану (ширина, висота) - кросплатформено"""
    try:
        root = tk.Tk()
        root.withdraw()
        width = root.winfo_screenwidth()
        height = root.winfo_screenheight()
        root.destroy()
        return (width, height)
    except (tk.TclError, RuntimeError, AttributeError) as e:
        print(f"[Helpers] Get screen size error / Ошибка получения размера экрана / Помилка отримання розміру екрану: {e}")
        return (1920, 1080)


def is_admin() -> bool:
    """Check if running as administrator (Windows only)
    Проверить, запущено ли от имени администратора (только Windows)
    Перевірити, чи запущено від імені адміністратора (тільки Windows)"""
    if not _IS_WINDOWS:
        return False
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except (AttributeError, OSError, TypeError) as e:
        print(f"[Helpers] Admin check error / Ошибка проверки администратора / Помилка перевірки адміністратора: {e}")
        return False


def get_platform_info() -> Dict[str, Any]:
    """Get detailed platform information (cross-platform)
    Получить детальную информацию о платформе (кросс-платформенно)
    Отримати детальну інформацію про платформу (кросплатформено)"""
    info = {
        'system': platform.system(),
        'release': platform.release(),
        'version': platform.version(),
        'machine': platform.machine(),
        'processor': platform.processor(),
        'python_version': sys.version,
        'is_admin': is_admin() if _IS_WINDOWS else False,
        'is_64bit': sys.maxsize > 2**32,
    }

    if _IS_LINUX:
        info['desktop_environment'] = get_linux_desktop_environment()
        info['is_wayland'] = is_wayland()
        info['scaling'] = get_system_scaling()
    elif _IS_MACOS:
        info['scaling'] = get_system_scaling()
    elif _IS_WINDOWS:
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
            info['windows_version'] = winreg.QueryValueEx(key, "ProductName")[0]
            winreg.CloseKey(key)
        except (ImportError, OSError, WindowsError, TypeError) as e:
            print(f"[Helpers] Windows version detection error / Ошибка определения версии Windows / Помилка визначення версії Windows: {e}")

    return info


# ==================== HELPER UTILITIES ====================

def format_time(seconds: int) -> str:
    """Format seconds into human readable string
    Форматировать секунды в человекочитаемую строку
    Форматувати секунди в читабельний рядок"""
    if seconds < 0:
        return "0 сек / 0 sec"
    elif seconds < 60:
        return f"{seconds} сек / sec"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes} мин / min"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours} ч / h"
    else:
        days = seconds // 86400
        return f"{days} дн / d"


def truncate_string(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """Truncate string to max length
    Обрезать строку до максимальной длины
    Обрізати рядок до максимальної довжини"""
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def is_valid_filename(filename: str) -> bool:
    """Check if filename is valid (cross-platform)
    Проверить, является ли имя файла допустимым (кросс-платформенно)
    Перевірити, чи є ім'я файлу допустимим (кросплатформено)"""
    if not filename:
        return False
    invalid_chars = '<>:"/\\|?*'
    return not any(c in invalid_chars for c in filename)


def ensure_dir(path: str) -> bool:
    """Ensure directory exists, create if not (cross-platform)
    Убедиться, что директория существует, создать если нет (кросс-платформенно)
    Переконатися, що директорія існує, створити якщо ні (кросплатформено)"""
    try:
        os.makedirs(path, exist_ok=True)
        if not _IS_WINDOWS:
            os.chmod(path, 0o700)
        return True
    except (PermissionError, OSError, IOError) as e:
        print(f"[Helpers] Failed to create directory {path}: {e} / Не удалось создать директорию {path} / Не вдалося створити директорію {path}")
        return False


def get_file_size_mb(file_path: str) -> float:
    """Get file size in megabytes
    Получить размер файла в мегабайтах
    Отримати розмір файлу в мегабайтах"""
    try:
        size = os.path.getsize(file_path)
        return size / (1024 * 1024)
    except (OSError, IOError, PermissionError) as e:
        print(f"[Helpers] File size error / Ошибка размера файла / Помилка розміру файлу: {e}")
        return 0.0


def safe_remove_file(file_path: str, max_attempts: int = 3) -> bool:
    """Safely remove file with retries (cross-platform)
    Безопасно удалить файл с повторными попытками (кросс-платформенно)
    Безпечно видалити файл з повторними спробами (кросплатформено)"""
    for attempt in range(max_attempts):
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
            return True
        except (PermissionError, OSError, IOError) as e:
            if attempt == max_attempts - 1:
                print(f"[Helpers] Failed to remove file {file_path}: {e} / Не удалось удалить файл {file_path} / Не вдалося видалити файл {file_path}")
                return False
            time.sleep(0.1 * (attempt + 1))
    return False


__all__ = [
    'get_global_radius',
    'set_global_radius',
    'center_screen',
    'center_window_relative',
    'get_resource_path',
    'clear_resource_cache',
    'play_sound',
    'is_windows',
    'is_macos',
    'is_linux',
    'get_platform',
    'apply_window_rounding',
    'set_window_icon',
    'get_screen_size',
    'is_admin',
    'get_platform_info',
    'get_system_scaling',
    'get_linux_desktop_environment',
    'is_wayland',
    'apply_linux_theme',
    'apply_macos_theme',
    'format_time',
    'truncate_string',
    'is_valid_filename',
    'ensure_dir',
    'get_file_size_mb',
    'safe_remove_file',
    'get_base_dir',
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
]