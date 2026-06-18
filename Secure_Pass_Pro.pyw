#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Secure Pass Pro v4.0 — Cryptographically secure password generator
Author: Maxim Melnikov

Secure Pass Pro v4.0 — Криптографически безопасный генератор паролей
Secure Pass Pro v4.0 — Криптографічно безпечний генератор паролів

FIXED #54: Add current directory to path BEFORE any local imports
FIXED #EX3: Replaced broad Exception with specific exceptions (RuntimeError, OSError, tk.TclError, etc.)
FIXED #EX3: Removed bare 'except:' statements
FIXED #TEST3: Fixed permission error handling for config save

Исправлено #54: Добавляем текущую директорию в путь ДО любых локальных импортов
Исправлено #EX3: Заменены общие except Exception на конкретные исключения
Исправлено #EX3: Убраны голые 'except:' операторы
Исправлено #TEST3: Исправлена обработка ошибок прав доступа при сохранении конфига

Виправлено #54: Додаємо поточну директорію до шляху ДО будь-яких локальних імпортів
Виправлено #EX3: Замінено загальні except Exception на конкретні винятки
Виправлено #EX3: Прибрано голі 'except:' оператори
Виправлено #TEST3: Виправлено обробку помилок доступу при збереженні конфігу
"""

import sys
import os
import json
<<<<<<< HEAD
=======
import traceback
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
import tkinter as tk

# FIXED #54: Add current directory to path BEFORE any local imports
# Get the directory where this script is located
_script_dir = os.path.dirname(os.path.abspath(__file__))
if _script_dir not in sys.path:
    sys.path.insert(0, _script_dir)

# Also add parent directory if needed (for frozen apps)
_parent_dir = os.path.dirname(_script_dir)
if _parent_dir not in sys.path and _parent_dir != _script_dir:
    sys.path.insert(0, _parent_dir)

# Setup logging early
# Now we can import local modules safely
from utils.logger import get_logger, log_crash_report
logger = get_logger("launcher")

# Anti-debugging protection (must be early)
try:
    from security.antidebug import init_anti_debug
    init_anti_debug()
    logger.debug("Anti-debugging initialized")
except ImportError:
    logger.warning("Anti-debug module not available")
except (AttributeError, RuntimeError, OSError) as e:
    logger.error(f"Anti-debug error: {e}")


def get_config_file() -> str:
    """
    Get configuration file path

    Получить путь к файлу конфигурации
    Отримати шлях до файлу конфігурації
    """
    program_dir = _script_dir
    config_dir = os.path.join(program_dir, '.securepass')
    try:
        os.makedirs(config_dir, exist_ok=True)
    except (OSError, IOError, PermissionError) as e:
        logger.warning(f"Cannot create config directory: {e}")
        # Fallback to temp directory
        import tempfile
        config_dir = os.path.join(tempfile.gettempdir(), 'securepasspro')
        os.makedirs(config_dir, exist_ok=True)
    return os.path.join(config_dir, 'config.json')


CONFIG_FILE = get_config_file()


if __name__ == "__main__":
    try:
        from gui.main_window import SecurePassPro
        from security.master import MasterPassword
        import customtkinter as ctk

        logger.info("Starting Secure Pass Pro v4.0")

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        startup_lang = "RU"
        startup_theme = "dark"

        # Load config with proper error handling
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                if cfg.get("LANG") in ("RU", "EN", "UA"):
                    startup_lang = cfg["LANG"]
                if cfg.get("THEME") == "Light":
                    startup_theme = "light"
                elif cfg.get("THEME") == "Dark":
                    startup_theme = "dark"
                logger.info(f"Loaded config: lang={startup_lang}, theme={startup_theme}")
        except (json.JSONDecodeError, OSError, IOError, PermissionError) as e:
            logger.error(f"Config load error: {e}")
            # Continue with defaults

        # Master password prompt
        try:
            if not MasterPassword.prompt_on_startup(startup_lang, startup_theme):
                logger.info("Exit on master password cancel")
                sys.exit(0)
        except (ImportError, AttributeError, RuntimeError, OSError) as e:
            logger.error(f"Master password prompt error: {e}")
            sys.exit(1)

        # Start application
        try:
            app = SecurePassPro()
            logger.info("Application started successfully")
            app.mainloop()
        except (RuntimeError, OSError, tk.TclError, AttributeError) as e:
            logger.critical(f"Application runtime error: {e}")
            log_crash_report(e, {"stage": "main"})
            sys.exit(1)

    # Import error handling
    except (ImportError, AttributeError, RuntimeError, OSError, tk.TclError) as e:
        logger.critical(f"Import error: {e}")
        log_crash_report(e, {"stage": "import"})

        # Get language for error message
        _error_lang = "RU"
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r", encoding="utf-8") as _f:
                    _cfg = json.load(_f)
                if _cfg.get("LANG") in ("RU", "EN", "UA"):
                    _error_lang = _cfg["LANG"]
        except (json.JSONDecodeError, OSError, IOError, PermissionError):
            pass

        # Error messages in 3 languages
        if _error_lang == "EN":
            error_title = "Error"
            error_message = f"Required modules missing!\n\n{str(e)}\n\nMake sure all modules are in place."
        elif _error_lang == "UA":
            error_title = "Помилка"
            error_message = f"Відсутні необхідні модулі!\n\n{str(e)}\n\nПереконайтеся, що всі модулі на місці."
        else:  # RU
            error_title = "Ошибка"
            error_message = f"Отсутствуют необходимые модули!\n\n{str(e)}\n\nУбедитесь, что все модули на месте."

        root = tk.Tk()
        root.withdraw()
        from tkinter import messagebox
        messagebox.showerror(error_title, error_message)
        sys.exit(1)

    # Fatal error handling
    except (RuntimeError, OSError, ImportError, AttributeError, tk.TclError, KeyError, ValueError, TypeError) as e:
        logger.critical(f"Fatal error: {e}")
        log_crash_report(e, {"stage": "fatal"})

        # Get language for error message
        _error_lang = "RU"
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r", encoding="utf-8") as _f:
                    _cfg = json.load(_f)
                if _cfg.get("LANG") in ("RU", "EN", "UA"):
                    _error_lang = _cfg["LANG"]
        except (json.JSONDecodeError, OSError, IOError, PermissionError):
            pass

        # Error messages in 3 languages
        if _error_lang == "EN":
            error_title = "Fatal Error"
            error_message = f"Fatal error:\n\n{str(e)}\n\nPlease contact support."
        elif _error_lang == "UA":
            error_title = "Фатальна помилка"
            error_message = f"Фатальна помилка:\n\n{str(e)}\n\nБудь ласка, зв'яжіться з підтримкою."
        else:  # RU
            error_title = "Фатальная ошибка"
            error_message = f"Фатальная ошибка:\n\n{str(e)}\n\nПожалуйста, свяжитесь с поддержкой."

        root = tk.Tk()
        root.withdraw()
        from tkinter import messagebox
        messagebox.showerror(error_title, error_message)
        sys.exit(1)

    # Keyboard interrupt handling (no error message needed)
    except (KeyboardInterrupt, SystemExit):
        logger.info("Application interrupted by user")
        sys.exit(0)