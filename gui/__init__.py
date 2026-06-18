<<<<<<< HEAD
"""
GUI module - main window and dialogs

Модуль GUI - главное окно и диалоги
Модуль GUI - головне вікно та діалоги

FIXED: Added full type hints for all exports
"""

from typing import List, Dict, Any, Optional, Tuple, Union, Callable, TypeVar, cast

from gui.main_window import SecurePassPro
from gui.dialogs import CTkMessageBox, CTkInputDialog
from gui.widgets import ToolTip

# ==================== EXPORTS ====================

__all__: List[str] = [
    'SecurePassPro',
    'CTkMessageBox',
    'CTkInputDialog',
    'ToolTip',
]
=======
"""
GUI module - main window and dialogs

Модуль GUI - главное окно и диалоги
Модуль GUI - головне вікно та діалоги
"""
from gui.main_window import SecurePassPro
from gui.dialogs import CTkMessageBox, CTkInputDialog
from gui.widgets import ToolTip

__all__ = ['SecurePassPro', 'CTkMessageBox', 'CTkInputDialog', 'ToolTip']
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
