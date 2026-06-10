"""
Auto-Type — cross-platform auto-type for Secure Pass Pro
Auto-Type — кросс-платформенная автовставка для Secure Pass Pro
Auto-Type — кросплатформений автовведення для Secure Pass Pro

Windows : Win32 SendInput (ctypes)
Linux   : xdotool (if available), xclip/xsel fallback
macOS   : osascript

Usage / Использование / Використання:
    from utils.autotype import AutoType
    AutoType.clipboard_paste("MyP@ss!", clear_after=15)
    AutoType.type_to_active_window("MyP@ss!")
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

# EN: Initialize logger
# RU: Инициализация логгера
# UA: Ініціалізація логера
logger = get_logger("autotype")
_WIN = platform.system() == "Windows"
_LIN = platform.system() == "Linux"
_MAC = platform.system() == "Darwin"


# ─────────────────────────────────────────────────────────────────────────────
# CLIPBOARD FUNCTIONS / ФУНКЦИИ БУФЕРА ОБМЕНА / ФУНКЦІЇ БУФЕРА ОБМІНУ
# ─────────────────────────────────────────────────────────────────────────────

def _set_clipboard(text: str) -> bool:
    """
    Copy text to clipboard using platform-specific methods.
    Копирование текста в буфер обмена.
    Копіювання тексту в буфер обміну.
    """
    # EN: Try pyperclip first (most reliable)
    # RU: Сначала пробуем pyperclip (наиболее надёжный)
    # UA: Спочатку пробуємо pyperclip (найнадійніший)
    try:
        import pyperclip
        pyperclip.copy(text)
        logger.debug("Clipboard set via pyperclip")
        return True
    except (ImportError, AttributeError, RuntimeError, OSError) as e:
        logger.debug(f"Pyperclip failed, trying fallback: {e}")
    
    # EN: Windows fallback using Win32 API
    # RU: Резервный вариант для Windows через Win32 API
    # UA: Резервний варіант для Windows через Win32 API
    if _WIN:
        try:
            import ctypes
            CF_UNICODETEXT = 13
            data = text.encode("utf-16-le") + b"\x00\x00"
            
            ctypes.windll.user32.OpenClipboard(0)
            ctypes.windll.user32.EmptyClipboard()
            
            h_mem = ctypes.windll.kernel32.GlobalAlloc(0x0002, len(data))
            p_mem = ctypes.windll.kernel32.GlobalLock(h_mem)
            ctypes.memmove(p_mem, data, len(data))
            ctypes.windll.kernel32.GlobalUnlock(h_mem)
            
            ctypes.windll.user32.SetClipboardData(CF_UNICODETEXT, h_mem)
            ctypes.windll.user32.CloseClipboard()
            logger.debug("Clipboard set via Win32 API")
            return True
        except (AttributeError, OSError) as e:
            logger.debug(f"Win32 clipboard fallback failed: {e}")
    
    # EN: Linux fallback using xclip or xsel
    # RU: Резервный вариант для Linux через xclip или xsel
    # UA: Резервний варіант для Linux через xclip або xsel
    if _LIN:
        for cmd in [["xclip", "-selection", "clipboard"], 
                    ["xsel", "--clipboard", "--input"]]:
            try:
                proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                proc.communicate(input=text.encode(), timeout=3)
                if proc.returncode == 0:
                    logger.debug(f"Clipboard set via {cmd[0]}")
                    return True
            except (FileNotFoundError, subprocess.TimeoutExpired, OSError) as e:
                logger.debug(f"Linux clipboard tool '{cmd[0]}' failed: {e}")
                continue
    
    # EN: macOS fallback using pbcopy
    # RU: Резервный вариант для macOS через pbcopy
    # UA: Резервний варіант для macOS через pbcopy
    if _MAC:
        try:
            proc = subprocess.Popen(["pbcopy"], stdin=subprocess.PIPE)
            proc.communicate(input=text.encode(), timeout=3)
            if proc.returncode == 0:
                logger.debug("Clipboard set via pbcopy")
                return True
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError) as e:
            logger.debug(f"macOS pbcopy failed: {e}")
    
    logger.error("Failed to set clipboard with all methods")
    return False


def _paste_clipboard() -> bool:
    """
    Paste clipboard content using Ctrl+V simulation.
    Вставка содержимого буфера обмена через Ctrl+V.
    Вставка вмісту буфера обміну через Ctrl+V.
    """
    time.sleep(0.1)  # EN: Small delay for stability / Небольшая задержка / Невелика затримка
    
    # EN: Windows paste simulation
    # RU: Симуляция вставки в Windows
    # UA: Симуляція вставки в Windows
    if _WIN:
        try:
            import ctypes
            VK_CONTROL = 0x11
            VK_V = 0x56
            KEYEVENTF_KEYUP = 0x0002
            
            ctypes.windll.user32.keybd_event(VK_CONTROL, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_V, 0, 0, 0)
            time.sleep(0.05)
            ctypes.windll.user32.keybd_event(VK_V, 0, KEYEVENTF_KEYUP, 0)
            ctypes.windll.user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
            logger.debug("Paste simulation via Win32 API")
            return True
        except (AttributeError, OSError) as e:
            logger.debug(f"Win32 paste simulation failed: {e}")
    
    # EN: Linux paste simulation using xdotool
    # RU: Симуляция вставки в Linux через xdotool
    # UA: Симуляція вставки в Linux через xdotool
    if _LIN:
        try:
            subprocess.run(["xdotool", "key", "ctrl+v"], 
                          timeout=3, check=True)
            logger.debug("Paste simulation via xdotool")
            return True
        except (FileNotFoundError, subprocess.CalledProcessError, 
                subprocess.TimeoutExpired) as e:
            logger.debug(f"Linux paste simulation failed: {e}")
    
    # EN: macOS paste simulation using osascript
    # RU: Симуляция вставки в macOS через osascript
    # UA: Симуляція вставки в macOS через osascript
    if _MAC:
        try:
            subprocess.run(["osascript", "-e",
                'tell application "System Events" to keystroke "v" using {command down}'],
                timeout=3, check=True)
            logger.debug("Paste simulation via osascript")
            return True
        except (FileNotFoundError, subprocess.CalledProcessError,
                subprocess.TimeoutExpired) as e:
            logger.debug(f"macOS paste simulation failed: {e}")
    
    logger.warning("No paste simulation method available")
    return False


# ─────────────────────────────────────────────────────────────────────────────
# DIRECT TYPING FUNCTIONS / ФУНКЦИИ ПРЯМОГО ВВОДА / ФУНКЦІЇ ПРЯМОГО ВВЕДЕННЯ
# ─────────────────────────────────────────────────────────────────────────────

def _type_xdotool(text: str, delay_ms: int = 30) -> bool:
    """
    Type text directly using xdotool (Linux).
    Прямой ввод текста через xdotool (Linux).
    Пряме введення тексту через xdotool (Linux).
    """
    try:
        timeout = max(10, len(text) * delay_ms / 1000 + 5)
        subprocess.run([
            "xdotool", "type", f"--delay={delay_ms}",
            "--clearmodifiers", "--", text
        ], timeout=timeout, check=True)
        logger.debug(f"Typed {len(text)} chars via xdotool")
        return True
    except (FileNotFoundError, subprocess.CalledProcessError,
            subprocess.TimeoutExpired, OSError) as e:
        logger.debug(f"xdotool typing failed: {e}")
        return False


def _type_win32(text: str, delay_ms: int = 30) -> bool:
    """
    Type text directly using Win32 SendInput (Windows).
    Прямой ввод текста через Win32 SendInput (Windows).
    Пряме введення тексту через Win32 SendInput (Windows).
    """
    try:
        import ctypes
        from ctypes import wintypes
        
        KEYEVENTF_KEYUP = 0x0002
        KEYEVENTF_UNICODE = 0x0004
        
        class KEYBDINPUT(ctypes.Structure):
            _fields_ = [
                ("wVk", wintypes.WORD),
                ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))
            ]
        
        class INPUT_UNION(ctypes.Union):
            _fields_ = [("ki", KEYBDINPUT)]
        
        class INPUT(ctypes.Structure):
            _fields_ = [("type", wintypes.DWORD), ("union", INPUT_UNION)]
        
        INPUT_KEYBOARD = 1
        
        for ch in text:
            # EN: Key down event
            # RU: Событие нажатия клавиши
            # UA: Подія натискання клавіші
            inp_down = INPUT(type=INPUT_KEYBOARD)
            inp_down.union.ki = KEYBDINPUT(
                wVk=0, wScan=ord(ch), dwFlags=KEYEVENTF_UNICODE, time=0, dwExtraInfo=None
            )
            ctypes.windll.user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(inp_down))
            
            # EN: Key up event
            # RU: Событие отпускания клавиши
            # UA: Подія відпускання клавіші
            inp_up = INPUT(type=INPUT_KEYBOARD)
            inp_up.union.ki = KEYBDINPUT(
                wVk=0, wScan=ord(ch), 
                dwFlags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 
                time=0, dwExtraInfo=None
            )
            ctypes.windll.user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(inp_up))
            
            time.sleep(delay_ms / 1000)
        
        logger.debug(f"Typed {len(text)} chars via Win32 SendInput")
        return True
    except (AttributeError, OSError, TypeError) as e:
        logger.debug(f"Win32 typing failed: {e}")
        return False


def _type_osascript(text: str) -> bool:
    """
    Type text directly using osascript (macOS).
    Прямой ввод текста через osascript (macOS).
    Пряме введення тексту через osascript (macOS).
    """
    # EN: Escape special characters
    # RU: Экранирование специальных символов
    # UA: Екранування спеціальних символів
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    
    try:
        subprocess.run([
            "osascript", "-e",
            f'tell application "System Events" to keystroke "{escaped}"'
        ], timeout=max(10, len(text) + 5), check=True)
        logger.debug(f"Typed {len(text)} chars via osascript")
        return True
    except (FileNotFoundError, subprocess.CalledProcessError,
            subprocess.TimeoutExpired, OSError) as e:
        logger.debug(f"macOS typing failed: {e}")
        return False


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC API / ПУБЛИЧНЫЙ API / ПУБЛІЧНИЙ API
# ─────────────────────────────────────────────────────────────────────────────

class AutoType:
    """
    Cross-platform password auto-type.
    Кросс-платформенная автовставка паролей.
    Кросплатформений автовведення паролів.
    
    Methods / Методы / Методи:
        is_available() - Check if auto-type is available
        type_to_active_window(text, delay_ms) - Type text directly
        clipboard_paste(text, clear_after, do_paste, on_clear) - Use clipboard method
        get_platform_info() - Get platform debugging information
    """

    @staticmethod
    def is_available() -> bool:
        """
        Check if auto-type is available on current platform.
        Проверка доступности автовставки на текущей платформе.
        Перевірка доступності автовведення на поточній платформі.
        """
        if _WIN:
            try:
                import ctypes
                # EN: Just check if user32 is accessible
                # RU: Просто проверяем доступность user32
                # UA: Просто перевіряємо доступність user32
                return bool(ctypes.windll.user32)
            except (AttributeError, OSError) as e:
                logger.debug(f"Windows auto-type not available: {e}")
                return False
        
        if _LIN:
            available = any(shutil.which(tool) for tool in ("xdotool", "xclip", "xsel"))
            if not available:
                logger.debug("Linux auto-type not available (xdotool/xclip/xsel missing)")
            return available
        
        if _MAC:
            available = shutil.which("osascript") is not None
            if not available:
                logger.debug("macOS auto-type not available (osascript missing)")
            return available
        
        logger.warning(f"Unknown platform: {platform.system()}")
        return False

    @staticmethod
    def type_to_active_window(text: str, delay_ms: int = 30) -> bool:
        """
        Type text char-by-char into the currently focused window.
        Ввод текста посимвольно в активное окно.
        Введення тексту посимвольно в активне вікно.
        
        Args:
            text: Text to type / Текст для ввода / Текст для введення
            delay_ms: Delay between keystrokes in milliseconds / Задержка в мс / Затримка в мс
        
        Returns:
            True if successful, False otherwise / True при успехе / True при успіху
        """
        if not text:
            logger.debug("Empty text, nothing to type")
            return True
        
        # EN: Try platform-specific direct typing
        # RU: Пробуем платформозависимый прямой ввод
        # UA: Пробуємо платформозалежне пряме введення
        if _LIN and shutil.which("xdotool"):
            return _type_xdotool(text, delay_ms)
        
        if _WIN:
            return _type_win32(text, delay_ms)
        
        if _MAC:
            return _type_osascript(text)
        
        # EN: Universal fallback - use clipboard method
        # RU: Универсальный вариант - через буфер обмена
        # UA: Універсальний варіант - через буфер обміну
        logger.info("Direct typing not available, falling back to clipboard paste")
        return AutoType.clipboard_paste(text, clear_after=15, do_paste=True)

    @staticmethod
    def clipboard_paste(text: str, clear_after: int = 15,
                        do_paste: bool = True,
                        on_clear: Optional[Callable] = None) -> bool:
        """
        Copy to clipboard → optionally Ctrl+V → auto-clear after N seconds.
        Копирование в буфер → опционально Ctrl+V → автоочистка через N секунд.
        Копіювання в буфер → опціонально Ctrl+V → автоочищення через N секунд.
        
        Args:
            text: Text to copy / Текст для копирования / Текст для копіювання
            clear_after: Seconds until clipboard clear (0 = no clear) / Секунд до очистки / Секунд до очищення
            do_paste: Whether to simulate Ctrl+V / Симулировать вставку / Симулювати вставку
            on_clear: Callback after clipboard clear / Колбэк после очистки / Колбек після очищення
        
        Returns:
            True if successful, False otherwise / True при успехе / True при успіху
        """
        if not text:
            logger.debug("Empty text, nothing to copy")
            return False
        
        # EN: Copy to clipboard
        # RU: Копирование в буфер
        # UA: Копіювання в буфер
        if not _set_clipboard(text):
            logger.error("Failed to set clipboard")
            return False
        
        # EN: Paste if requested
        # RU: Вставляем если запрошено
        # UA: Вставляємо якщо запитувано
        if do_paste:
            if not _paste_clipboard():
                logger.warning("Paste simulation failed, but clipboard is set")
        
        # EN: Schedule clipboard clearing
        # RU: Планируем очистку буфера
        # UA: Плануємо очищення буфера
        if clear_after > 0:
            def _clear():
                time.sleep(clear_after)
                _set_clipboard("")
                logger.debug(f"Clipboard cleared after {clear_after}s")
                if on_clear:
                    try:
                        on_clear()
                        logger.debug("on_clear callback executed successfully")
                    except (RuntimeError, AttributeError, TypeError) as e:
                        logger.debug(f"on_clear callback error: {e}")
            
            thread = threading.Thread(target=_clear, daemon=True)
            thread.start()
            logger.debug(f"Scheduled clipboard clear in {clear_after}s")
        
        return True

    # EN: Alias for backward compatibility
    # RU: Алиас для обратной совместимости
    # UA: Аліас для зворотної сумісності
    type_text = type_to_active_window

    @staticmethod
    def get_platform_info() -> dict:
        """
        Get platform information for debugging.
        Получение информации о платформе для отладки.
        Отримання інформації про платформу для налагодження.
        
        Returns:
            Dictionary with platform details / Словарь с деталями / Словник з деталями
        """
        info = {
            "platform": platform.system(),
            "platform_release": platform.release(),
            "available": AutoType.is_available(),
            "python_version": sys.version.split()[0]
        }
        
        if _LIN:
            info["xdotool"] = shutil.which("xdotool") is not None
            info["xclip"] = shutil.which("xclip") is not None
            info["xsel"] = shutil.which("xsel") is not None
        
        if _WIN:
            try:
                import ctypes
                info["win32_api_available"] = hasattr(ctypes.windll, 'user32')
            except (ImportError, AttributeError):
                info["win32_api_available"] = False
        
        if _MAC:
            info["osascript"] = shutil.which("osascript") is not None
            info["pbcopy"] = shutil.which("pbcopy") is not None
        
        return info


__all__ = ["AutoType"]