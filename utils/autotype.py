<<<<<<< Updated upstream
"""
Auto-Type — кросс-платформенная автовставка для Secure Pass Pro
Auto-Type — cross-platform auto-type for Secure Pass Pro
Auto-Type — кросплатформений автовведення для Secure Pass Pro

Windows : Win32 SendInput (ctypes)
Linux   : xdotool (if available), xclip/xsel fallback
macOS   : osascript

Usage / Использование / Використання:
    from utils.autotype import AutoType
    AutoType.clipboard_paste("MyP@ss!", clear_after=15)
    AutoType.type_to_active_window("MyP@ss!")

FIXED #SEC-5: Replaced all 'except: pass' patterns with proper error handling and logging
FIXED #SEC-7: Replaced broad 'except Exception' with specific exception types
ИСПРАВЛЕНО #SEC-5: Заменены все паттерны 'except: pass' на правильную обработку ошибок и логирование
ИСПРАВЛЕНО #SEC-7: Заменены широкие 'except Exception' на конкретные типы исключений
ВИПРАВЛЕНО #SEC-5: Замінено всі патерни 'except: pass' на правильну обробку помилок та логування
ВИПРАВЛЕНО #SEC-7: Замінено широкі 'except Exception' на конкретні типи винятків
"""

import os
import sys
import time
import threading
import subprocess
import platform
import shutil
from typing import Optional, Callable

from utils.logger import get_logger

logger = get_logger("autotype")
_WIN = platform.system() == "Windows"
_LIN = platform.system() == "Linux"
_MAC = platform.system() == "Darwin"


# ── clipboard ──────────────────────────────────────────────────────────────
def _set_clipboard(text: str) -> bool:
    """
    Set clipboard content using platform-specific method.

    Устанавливает содержимое буфера обмена платформо-зависимым методом.
    Встановлює вміст буфера обміну платформо-залежним методом.
    """
    # Try pyperclip first (most reliable)
    try:
        import pyperclip
        pyperclip.copy(text)
        return True
    except ImportError as e:
        logger.debug(f"pyperclip not available: {e}")
    except (AttributeError, RuntimeError, OSError) as e:
        logger.debug(f"pyperclip error: {e}")

    # Windows fallback
    if _WIN:
        try:
            import ctypes
            CF_UNICODETEXT = 13
            data = text.encode("utf-16-le") + b"\x00\x00"
            ctypes.windll.user32.OpenClipboard(0)
            ctypes.windll.user32.EmptyClipboard()
            h = ctypes.windll.kernel32.GlobalAlloc(0x0002, len(data))
            if h:
                p = ctypes.windll.kernel32.GlobalLock(h)
                if p:
                    ctypes.memmove(p, data, len(data))
                    ctypes.windll.kernel32.GlobalUnlock(h)
                    ctypes.windll.user32.SetClipboardData(CF_UNICODETEXT, h)
            ctypes.windll.user32.CloseClipboard()
            return True
        except AttributeError as e:
            logger.debug(f"Windows clipboard error (attribute): {e}")
        except OSError as e:
            logger.debug(f"Windows clipboard error (OS): {e}")

    # Linux fallback (xclip / xsel)
    if _LIN:
        for cmd in [["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]]:
            try:
                p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                p.communicate(input=text.encode(), timeout=3)
                if p.returncode == 0:
                    return True
            except FileNotFoundError:
                logger.debug(f"Command not found: {cmd[0]}")
                continue
            except subprocess.TimeoutExpired as e:
                logger.debug(f"Timeout setting clipboard with {cmd[0]}: {e}")
                continue
            except OSError as e:
                logger.debug(f"OS error setting clipboard with {cmd[0]}: {e}")
                continue

    # macOS fallback
    if _MAC:
        try:
            p = subprocess.Popen(["pbcopy"], stdin=subprocess.PIPE)
            p.communicate(input=text.encode(), timeout=3)
            if p.returncode == 0:
                return True
        except FileNotFoundError:
            logger.debug("pbcopy not found")
        except subprocess.TimeoutExpired as e:
            logger.debug(f"Timeout setting clipboard with pbcopy: {e}")
        except OSError as e:
            logger.debug(f"OS error setting clipboard with pbcopy: {e}")

    logger.error("Failed to set clipboard using any method")
    return False


def _paste_clipboard() -> bool:
    """
    Paste clipboard content (Ctrl+V simulation).

    Вставляет содержимое буфера обмена (имитация Ctrl+V).
    Вставляє вміст буфера обміну (імітація Ctrl+V).
    """
    time.sleep(0.1)

    if _WIN:
        try:
            import ctypes
            VK_CONTROL = 0x11
            VK_V = 0x56
            KEYUP = 0x0002

            ctypes.windll.user32.keybd_event(VK_CONTROL, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_V, 0, 0, 0)
            time.sleep(0.05)
            ctypes.windll.user32.keybd_event(VK_V, 0, KEYUP, 0)
            ctypes.windll.user32.keybd_event(VK_CONTROL, 0, KEYUP, 0)
            return True
        except AttributeError as e:
            logger.debug(f"Windows paste error (attribute): {e}")
        except OSError as e:
            logger.debug(f"Windows paste error (OS): {e}")
        return False

    if _LIN:
        try:
            subprocess.run(["xdotool", "key", "ctrl+v"], timeout=3, check=True)
            return True
        except FileNotFoundError:
            logger.debug("xdotool not found for paste")
        except subprocess.CalledProcessError as e:
            logger.debug(f"xdotool paste failed: {e}")
        except subprocess.TimeoutExpired as e:
            logger.debug(f"xdotool paste timeout: {e}")
        return False

    if _MAC:
        try:
            subprocess.run([
                "osascript", "-e",
                'tell application "System Events" to keystroke "v" using {command down}'
            ], timeout=3, check=True)
            return True
        except FileNotFoundError:
            logger.debug("osascript not found for paste")
        except subprocess.CalledProcessError as e:
            logger.debug(f"osascript paste failed: {e}")
        except subprocess.TimeoutExpired as e:
            logger.debug(f"osascript paste timeout: {e}")
        return False

    logger.error("No platform-specific paste method available")
    return False


# ── direct typing ──────────────────────────────────────────────────────────
def _type_xdotool(text: str, delay_ms: int = 30) -> bool:
    """
    Type text using xdotool on Linux.

    Вводит текст с помощью xdotool на Linux.
    Вводить текст за допомогою xdotool на Linux.
    """
    try:
        subprocess.run([
            "xdotool", "type", f"--delay={delay_ms}",
            "--clearmodifiers", "--", text
        ], timeout=max(10, len(text) * delay_ms / 1000 + 5), check=True)
        return True
    except FileNotFoundError:
        logger.debug("xdotool not found for typing")
        return False
    except subprocess.CalledProcessError as e:
        logger.debug(f"xdotool typing failed: {e}")
        return False
    except subprocess.TimeoutExpired as e:
        logger.debug(f"xdotool typing timeout: {e}")
        return False
    except OSError as e:
        logger.debug(f"OS error with xdotool: {e}")
        return False


def _type_win32(text: str, delay_ms: int = 30) -> bool:
    """
    Type text using Win32 SendInput on Windows.

    Вводит текст с помощью Win32 SendInput на Windows.
    Вводить текст за допомогою Win32 SendInput на Windows.
    """
    try:
        import ctypes
        from ctypes import wintypes

        KEYUP = 0x0002
        UNICODE = 0x0004

        class KBD(ctypes.Structure):
            _fields_ = [
                ("wVk", wintypes.WORD),
                ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))
            ]

        class INP(ctypes.Structure):
            class _U(ctypes.Union):
                _fields_ = [("ki", KBD)]
            _anonymous_ = ("_input",)
            _fields_ = [("type", wintypes.DWORD), ("_input", _U)]

        for ch in text:
            for flags in (UNICODE, UNICODE | KEYUP):
                inp = INP(type=1, ki=KBD(wVk=0, wScan=ord(ch), dwFlags=flags))
                ctypes.windll.user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp))
            time.sleep(delay_ms / 1000)
        return True
    except ImportError as e:
        logger.debug(f"Windows typing import error: {e}")
        return False
    except AttributeError as e:
        logger.debug(f"Windows typing attribute error: {e}")
        return False
    except OSError as e:
        logger.debug(f"Windows typing OS error: {e}")
        return False


def _type_osascript(text: str) -> bool:
    """
    Type text using osascript on macOS.

    Вводит текст с помощью osascript на macOS.
    Вводить текст за допомогою osascript на macOS.
    """
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    try:
        subprocess.run([
            "osascript", "-e",
            f'tell application "System Events" to keystroke "{escaped}"'
        ], timeout=max(10, len(text) + 5), check=True)
        return True
    except FileNotFoundError:
        logger.debug("osascript not found for typing")
        return False
    except subprocess.CalledProcessError as e:
        logger.debug(f"osascript typing failed: {e}")
        return False
    except subprocess.TimeoutExpired as e:
        logger.debug(f"osascript typing timeout: {e}")
        return False
    except OSError as e:
        logger.debug(f"OS error with osascript: {e}")
        return False


# ── public API ─────────────────────────────────────────────────────────────
class AutoType:
    """
    Cross-platform password auto-type.

    Кросс-платформенная автовставка паролей.
    Кросплатформений автовведення паролів.
    """

    @staticmethod
    def is_available() -> bool:
        """
        Check if auto-type is available on current platform.

        Проверяет, доступна ли автовставка на текущей платформе.
        Перевіряє, чи доступне автовведення на поточній платформі.
        """
        if _WIN:
            try:
                import ctypes
                ctypes.windll.user32
                return True
            except (AttributeError, OSError) as e:
                logger.debug(f"Windows auto-type not available: {e}")
                return False
            except ImportError as e:
                logger.debug(f"ctypes not available: {e}")
                return False

        if _LIN:
            available = any(shutil.which(t) for t in ("xdotool", "xclip", "xsel"))
            if not available:
                logger.debug("Linux auto-type not available: xdotool/xclip/xsel not found")
            return available

        if _MAC:
            available = shutil.which("osascript") is not None
            if not available:
                logger.debug("macOS auto-type not available: osascript not found")
            return available

        logger.debug("Unknown platform for auto-type")
        return False

    @staticmethod
    def type_to_active_window(text: str, delay_ms: int = 30) -> bool:
        """
        Type text char-by-char into the currently focused window.

        Вводит текст посимвольно в текущее активное окно.
        Вводить текст символ за символом у поточне активне вікно.
        """
        if not text:
            return True

        if _LIN and shutil.which("xdotool"):
            return _type_xdotool(text, delay_ms)

        if _WIN:
            return _type_win32(text, delay_ms)

        if _MAC:
            return _type_osascript(text)

        # Universal fallback using clipboard
        logger.info("Using clipboard fallback for auto-type")
        return AutoType.clipboard_paste(text, clear_after=15, do_paste=True)

    @staticmethod
    def clipboard_paste(
        text: str,
        clear_after: int = 15,
        do_paste: bool = True,
        on_clear: Optional[Callable] = None
    ) -> bool:
        """
        Copy to clipboard → optionally Ctrl+V → auto-clear after N seconds.

        Скопировать в буфер → Ctrl+V → автоматически очистить через N секунд.
        Скопіювати в буфер → Ctrl+V → автоматично очистити через N секунд.
        """
        if not _set_clipboard(text):
            logger.error("Failed to set clipboard")
            return False

        if do_paste:
            _paste_clipboard()

        if clear_after > 0:
            def _clear():
                time.sleep(clear_after)
                _set_clipboard("")
                logger.debug(f"Clipboard cleared after {clear_after}s")
                if on_clear:
                    try:
                        on_clear()
                    except RuntimeError as e:
                        logger.debug(f"on_clear callback error (runtime): {e}")
                    except AttributeError as e:
                        logger.debug(f"on_clear callback error (attribute): {e}")
                    except TypeError as e:
                        logger.debug(f"on_clear callback error (type): {e}")

            threading.Thread(target=_clear, daemon=True).start()

        return True

    # alias / псевдоним / псевдонім
    type_text = type_to_active_window

    @staticmethod
    def get_platform_info() -> dict:
        """
        Get platform-specific auto-type information.

        Получает платформо-зависимую информацию об автовставке.
        Отримує платформо-залежну інформацію про автовведення.
        """
        info = {
            "platform": platform.system(),
            "available": AutoType.is_available()
        }

        if _LIN:
            info["xdotool"] = shutil.which("xdotool") is not None
            info["xclip"] = shutil.which("xclip") is not None
            info["xsel"] = shutil.which("xsel") is not None

        if _WIN:
            info["method"] = "Win32 SendInput"

        if _MAC:
            info["method"] = "osascript"

        return info


=======
"""
Auto-Type — кросс-платформенная автовставка для Secure Pass Pro
Auto-Type — cross-platform auto-type for Secure Pass Pro
Auto-Type — кросплатформений автовведення для Secure Pass Pro

Windows : Win32 SendInput (ctypes)
Linux   : xdotool (if available), xclip/xsel fallback
macOS   : osascript

Usage / Использование / Використання:
    from utils.autotype import AutoType
    AutoType.clipboard_paste("MyP@ss!", clear_after=15)
    AutoType.type_to_active_window("MyP@ss!")

FIXED #SEC-5: Replaced all 'except: pass' patterns with proper error handling and logging
FIXED #SEC-7: Replaced broad 'except Exception' with specific exception types
ИСПРАВЛЕНО #SEC-5: Заменены все паттерны 'except: pass' на правильную обработку ошибок и логирование
ИСПРАВЛЕНО #SEC-7: Заменены широкие 'except Exception' на конкретные типы исключений
ВИПРАВЛЕНО #SEC-5: Замінено всі патерни 'except: pass' на правильну обробку помилок та логування
ВИПРАВЛЕНО #SEC-7: Замінено широкі 'except Exception' на конкретні типи винятків
"""

import os
import sys
import time
import threading
import subprocess
import platform
import shutil
from typing import Optional, Callable

from utils.logger import get_logger

logger = get_logger("autotype")
_WIN = platform.system() == "Windows"
_LIN = platform.system() == "Linux"
_MAC = platform.system() == "Darwin"


# ── clipboard ──────────────────────────────────────────────────────────────
def _set_clipboard(text: str) -> bool:
    """
    Set clipboard content using platform-specific method.

    Устанавливает содержимое буфера обмена платформо-зависимым методом.
    Встановлює вміст буфера обміну платформо-залежним методом.
    """
    # Try pyperclip first (most reliable)
    try:
        import pyperclip
        pyperclip.copy(text)
        return True
    except ImportError as e:
        logger.debug(f"pyperclip not available: {e}")
    except (AttributeError, RuntimeError, OSError) as e:
        logger.debug(f"pyperclip error: {e}")

    # Windows fallback
    if _WIN:
        try:
            import ctypes
            CF_UNICODETEXT = 13
            data = text.encode("utf-16-le") + b"\x00\x00"
            ctypes.windll.user32.OpenClipboard(0)
            ctypes.windll.user32.EmptyClipboard()
            h = ctypes.windll.kernel32.GlobalAlloc(0x0002, len(data))
            if h:
                p = ctypes.windll.kernel32.GlobalLock(h)
                if p:
                    ctypes.memmove(p, data, len(data))
                    ctypes.windll.kernel32.GlobalUnlock(h)
                    ctypes.windll.user32.SetClipboardData(CF_UNICODETEXT, h)
            ctypes.windll.user32.CloseClipboard()
            return True
        except AttributeError as e:
            logger.debug(f"Windows clipboard error (attribute): {e}")
        except OSError as e:
            logger.debug(f"Windows clipboard error (OS): {e}")

    # Linux fallback (xclip / xsel)
    if _LIN:
        for cmd in [["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]]:
            try:
                p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                p.communicate(input=text.encode(), timeout=3)
                if p.returncode == 0:
                    return True
            except FileNotFoundError:
                logger.debug(f"Command not found: {cmd[0]}")
                continue
            except subprocess.TimeoutExpired as e:
                logger.debug(f"Timeout setting clipboard with {cmd[0]}: {e}")
                continue
            except OSError as e:
                logger.debug(f"OS error setting clipboard with {cmd[0]}: {e}")
                continue

    # macOS fallback
    if _MAC:
        try:
            p = subprocess.Popen(["pbcopy"], stdin=subprocess.PIPE)
            p.communicate(input=text.encode(), timeout=3)
            if p.returncode == 0:
                return True
        except FileNotFoundError:
            logger.debug("pbcopy not found")
        except subprocess.TimeoutExpired as e:
            logger.debug(f"Timeout setting clipboard with pbcopy: {e}")
        except OSError as e:
            logger.debug(f"OS error setting clipboard with pbcopy: {e}")

    logger.error("Failed to set clipboard using any method")
    return False


def _paste_clipboard() -> bool:
    """
    Paste clipboard content (Ctrl+V simulation).

    Вставляет содержимое буфера обмена (имитация Ctrl+V).
    Вставляє вміст буфера обміну (імітація Ctrl+V).
    """
    time.sleep(0.1)

    if _WIN:
        try:
            import ctypes
            VK_CONTROL = 0x11
            VK_V = 0x56
            KEYUP = 0x0002

            ctypes.windll.user32.keybd_event(VK_CONTROL, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_V, 0, 0, 0)
            time.sleep(0.05)
            ctypes.windll.user32.keybd_event(VK_V, 0, KEYUP, 0)
            ctypes.windll.user32.keybd_event(VK_CONTROL, 0, KEYUP, 0)
            return True
        except AttributeError as e:
            logger.debug(f"Windows paste error (attribute): {e}")
        except OSError as e:
            logger.debug(f"Windows paste error (OS): {e}")
        return False

    if _LIN:
        try:
            subprocess.run(["xdotool", "key", "ctrl+v"], timeout=3, check=True)
            return True
        except FileNotFoundError:
            logger.debug("xdotool not found for paste")
        except subprocess.CalledProcessError as e:
            logger.debug(f"xdotool paste failed: {e}")
        except subprocess.TimeoutExpired as e:
            logger.debug(f"xdotool paste timeout: {e}")
        return False

    if _MAC:
        try:
            subprocess.run([
                "osascript", "-e",
                'tell application "System Events" to keystroke "v" using {command down}'
            ], timeout=3, check=True)
            return True
        except FileNotFoundError:
            logger.debug("osascript not found for paste")
        except subprocess.CalledProcessError as e:
            logger.debug(f"osascript paste failed: {e}")
        except subprocess.TimeoutExpired as e:
            logger.debug(f"osascript paste timeout: {e}")
        return False

    logger.error("No platform-specific paste method available")
    return False


# ── direct typing ──────────────────────────────────────────────────────────
def _type_xdotool(text: str, delay_ms: int = 30) -> bool:
    """
    Type text using xdotool on Linux.

    Вводит текст с помощью xdotool на Linux.
    Вводить текст за допомогою xdotool на Linux.
    """
    try:
        subprocess.run([
            "xdotool", "type", f"--delay={delay_ms}",
            "--clearmodifiers", "--", text
        ], timeout=max(10, len(text) * delay_ms / 1000 + 5), check=True)
        return True
    except FileNotFoundError:
        logger.debug("xdotool not found for typing")
        return False
    except subprocess.CalledProcessError as e:
        logger.debug(f"xdotool typing failed: {e}")
        return False
    except subprocess.TimeoutExpired as e:
        logger.debug(f"xdotool typing timeout: {e}")
        return False
    except OSError as e:
        logger.debug(f"OS error with xdotool: {e}")
        return False


def _type_win32(text: str, delay_ms: int = 30) -> bool:
    """
    Type text using Win32 SendInput on Windows.

    Вводит текст с помощью Win32 SendInput на Windows.
    Вводить текст за допомогою Win32 SendInput на Windows.
    """
    try:
        import ctypes
        from ctypes import wintypes

        KEYUP = 0x0002
        UNICODE = 0x0004

        class KBD(ctypes.Structure):
            _fields_ = [
                ("wVk", wintypes.WORD),
                ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))
            ]

        class INP(ctypes.Structure):
            class _U(ctypes.Union):
                _fields_ = [("ki", KBD)]
            _anonymous_ = ("_input",)
            _fields_ = [("type", wintypes.DWORD), ("_input", _U)]

        for ch in text:
            for flags in (UNICODE, UNICODE | KEYUP):
                inp = INP(type=1, ki=KBD(wVk=0, wScan=ord(ch), dwFlags=flags))
                ctypes.windll.user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp))
            time.sleep(delay_ms / 1000)
        return True
    except ImportError as e:
        logger.debug(f"Windows typing import error: {e}")
        return False
    except AttributeError as e:
        logger.debug(f"Windows typing attribute error: {e}")
        return False
    except OSError as e:
        logger.debug(f"Windows typing OS error: {e}")
        return False


def _type_osascript(text: str) -> bool:
    """
    Type text using osascript on macOS.

    Вводит текст с помощью osascript на macOS.
    Вводить текст за допомогою osascript на macOS.
    """
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    try:
        subprocess.run([
            "osascript", "-e",
            f'tell application "System Events" to keystroke "{escaped}"'
        ], timeout=max(10, len(text) + 5), check=True)
        return True
    except FileNotFoundError:
        logger.debug("osascript not found for typing")
        return False
    except subprocess.CalledProcessError as e:
        logger.debug(f"osascript typing failed: {e}")
        return False
    except subprocess.TimeoutExpired as e:
        logger.debug(f"osascript typing timeout: {e}")
        return False
    except OSError as e:
        logger.debug(f"OS error with osascript: {e}")
        return False


# ── public API ─────────────────────────────────────────────────────────────
class AutoType:
    """
    Cross-platform password auto-type.

    Кросс-платформенная автовставка паролей.
    Кросплатформений автовведення паролів.
    """

    @staticmethod
    def is_available() -> bool:
        """
        Check if auto-type is available on current platform.

        Проверяет, доступна ли автовставка на текущей платформе.
        Перевіряє, чи доступне автовведення на поточній платформі.
        """
        if _WIN:
            try:
                import ctypes
                ctypes.windll.user32
                return True
            except (AttributeError, OSError) as e:
                logger.debug(f"Windows auto-type not available: {e}")
                return False
            except ImportError as e:
                logger.debug(f"ctypes not available: {e}")
                return False

        if _LIN:
            available = any(shutil.which(t) for t in ("xdotool", "xclip", "xsel"))
            if not available:
                logger.debug("Linux auto-type not available: xdotool/xclip/xsel not found")
            return available

        if _MAC:
            available = shutil.which("osascript") is not None
            if not available:
                logger.debug("macOS auto-type not available: osascript not found")
            return available

        logger.debug("Unknown platform for auto-type")
        return False

    @staticmethod
    def type_to_active_window(text: str, delay_ms: int = 30) -> bool:
        """
        Type text char-by-char into the currently focused window.

        Вводит текст посимвольно в текущее активное окно.
        Вводить текст символ за символом у поточне активне вікно.
        """
        if not text:
            return True

        if _LIN and shutil.which("xdotool"):
            return _type_xdotool(text, delay_ms)

        if _WIN:
            return _type_win32(text, delay_ms)

        if _MAC:
            return _type_osascript(text)

        # Universal fallback using clipboard
        logger.info("Using clipboard fallback for auto-type")
        return AutoType.clipboard_paste(text, clear_after=15, do_paste=True)

    @staticmethod
    def clipboard_paste(
        text: str,
        clear_after: int = 15,
        do_paste: bool = True,
        on_clear: Optional[Callable] = None
    ) -> bool:
        """
        Copy to clipboard → optionally Ctrl+V → auto-clear after N seconds.

        Скопировать в буфер → Ctrl+V → автоматически очистить через N секунд.
        Скопіювати в буфер → Ctrl+V → автоматично очистити через N секунд.
        """
        if not _set_clipboard(text):
            logger.error("Failed to set clipboard")
            return False

        if do_paste:
            _paste_clipboard()

        if clear_after > 0:
            def _clear():
                time.sleep(clear_after)
                _set_clipboard("")
                logger.debug(f"Clipboard cleared after {clear_after}s")
                if on_clear:
                    try:
                        on_clear()
                    except RuntimeError as e:
                        logger.debug(f"on_clear callback error (runtime): {e}")
                    except AttributeError as e:
                        logger.debug(f"on_clear callback error (attribute): {e}")
                    except TypeError as e:
                        logger.debug(f"on_clear callback error (type): {e}")

            threading.Thread(target=_clear, daemon=True).start()

        return True

    # alias / псевдоним / псевдонім
    type_text = type_to_active_window

    @staticmethod
    def get_platform_info() -> dict:
        """
        Get platform-specific auto-type information.

        Получает платформо-зависимую информацию об автовставке.
        Отримує платформо-залежну інформацію про автовведення.
        """
        info = {
            "platform": platform.system(),
            "available": AutoType.is_available()
        }

        if _LIN:
            info["xdotool"] = shutil.which("xdotool") is not None
            info["xclip"] = shutil.which("xclip") is not None
            info["xsel"] = shutil.which("xsel") is not None

        if _WIN:
            info["method"] = "Win32 SendInput"

        if _MAC:
            info["method"] = "osascript"

        return info


>>>>>>> Stashed changes
__all__ = ["AutoType"]