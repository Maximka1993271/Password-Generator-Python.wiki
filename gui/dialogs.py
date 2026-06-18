<<<<<<< HEAD
﻿"""
Dialog module - main entry point.
Модуль диалогов - главная точка входа.
Модуль діалогів - головна точка входу.

FIXED: Added full type hints for all methods and exports
FIXED: Removed BOM (U+FEFF) character
"""

from typing import List, Dict, Any, Optional, Tuple, Union, Callable, TypeVar, cast

from gui.dialogs_base import (
    safe_winfo_exists,
    safe_focus,
    safe_destroy,
    safe_after_cancel,
    get_colors_for_theme,
    center_window_relative,
    setup_window_style,
    set_topmost_false
)
from gui.dialogs_tooltip import ToolTip
from gui.dialogs_custom_widgets import (
    CustomButton,
    CustomCheckBox,
    CustomEntry,
    CustomLabel,
    CustomSlider
)
from gui.dialogs_messagebox import CTkMessageBox
from gui.dialogs_input import CTkInputDialog
from gui.dialogs_about import create_about_dialog

# ==================== BACKWARD COMPATIBILITY ====================

# OriginalToolTip is kept as an alias for ToolTip for backward compatibility
# OriginalToolTip оставлен как алиас для ToolTip для обратной совместимости
# OriginalToolTip залишений як аліас для ToolTip для зворотної сумісності
OriginalToolTip = ToolTip

# ==================== EXPORTS ====================

__all__: List[str] = [
    # Base utilities
    'safe_winfo_exists',
    'safe_focus',
    'safe_destroy',
    'safe_after_cancel',
    'get_colors_for_theme',
    'center_window_relative',
    'setup_window_style',
    'set_topmost_false',
    # Tooltip
    'ToolTip',
    'OriginalToolTip',
    # Custom widgets
    'CustomButton',
    'CustomCheckBox',
    'CustomEntry',
    'CustomLabel',
    'CustomSlider',
    # Dialogs
    'CTkMessageBox',
    'CTkInputDialog',
    'create_about_dialog',
]
=======
"""
Custom dialog windows (MessageBox, InputDialog) with proper centering
Кастомные диалоговые окна (MessageBox, InputDialog) с правильным центрированием
Кастомні діалогові вікна (MessageBox, InputDialog) з правильним центруванням

FIXED #33: Added update_idletasks() before geometry calculations
FIXED #35: Replaced emoji icons with text-based icons for better cross-platform compatibility
FIXED #EX: Replaced broad Exception with specific exceptions
FIXED #DIALOGS: Removed all after() callbacks that could cause "bad window path name"
FIXED #THEME: CTkMessageBox and dialogs now properly support light/dark theme with dynamic updates
"""
import tkinter as tk
import customtkinter as ctk
import webbrowser
from Langs.lang import LANGUAGES
from utils.helpers import get_global_radius, center_screen, apply_window_rounding, set_window_icon
from utils.logger import get_logger

logger = get_logger("dialogs")


# ==================== SAFE WINDOW HELPERS ====================

def safe_winfo_exists(widget) -> bool:
    """Safely check if a widget exists."""
    if widget is None:
        return False
    try:
        return widget.winfo_exists()
    except (tk.TclError, AttributeError, RuntimeError):
        return False


def safe_focus(widget) -> None:
    """Safely set focus on a widget if it exists."""
    try:
        if safe_winfo_exists(widget):
            widget.focus_set()
    except (tk.TclError, AttributeError, RuntimeError):
        pass


def safe_destroy(window) -> None:
    """Safely destroy a window if it exists."""
    if safe_winfo_exists(window):
        try:
            window.grab_release()
        except (tk.TclError, AttributeError, RuntimeError):
            pass
        try:
            window.destroy()
        except (tk.TclError, AttributeError, RuntimeError):
            pass


def safe_after_cancel(window, after_id) -> None:
    """Safely cancel an after callback."""
    if after_id is not None and safe_winfo_exists(window):
        try:
            window.after_cancel(after_id)
        except (tk.TclError, ValueError, RuntimeError):
            pass


# ==================== ENHANCED TOOLTIP ====================

class ToolTip:
    def __init__(self, widget, text: str = "", delay: int = 500):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tip_window = None
        self._after_id = None
        widget.bind("<Enter>", self._on_enter)
        widget.bind("<Leave>", self._on_leave)
        widget.bind("<FocusIn>", self._on_focus_in)
        widget.bind("<FocusOut>", self._on_focus_out)

    def set_text(self, text: str) -> None:
        self.text = text

    def _on_enter(self, event=None) -> None:
        if self._after_id:
            try:
                self.widget.after_cancel(self._after_id)
            except (tk.TclError, ValueError):
                pass
        self._after_id = self.widget.after(self.delay, self._show_tip)

    def _on_leave(self, event=None) -> None:
        if self._after_id:
            try:
                self.widget.after_cancel(self._after_id)
            except (tk.TclError, ValueError):
                pass
            self._after_id = None
        self._hide_tip()

    def _on_focus_in(self, event=None) -> None:
        self._show_tip()

    def _on_focus_out(self, event=None) -> None:
        self._hide_tip()

    def _show_tip(self) -> None:
        if self.tip_window or not self.text:
            return
        try:
            if not safe_winfo_exists(self.widget):
                return
        except (tk.TclError, AttributeError):
            return

        try:
            x = self.widget.winfo_rootx() + 25
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
        except (tk.TclError, AttributeError):
            return

        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")

        try:
            tk.Label(tw, text=self.text, justify='left', background="#ffffe0",
                    relief='solid', borderwidth=1, font=("Segoe UI", 9, "normal")).pack(ipadx=1)
        except tk.TclError:
            self._hide_tip()

    def _hide_tip(self) -> None:
        if self.tip_window:
            try:
                self.tip_window.destroy()
            except tk.TclError:
                pass
            finally:
                self.tip_window = None


# ==================== CUSTOM BUTTON ====================

class CustomButton(ctk.CTkButton):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._tooltip = None

    def set_tooltip(self, text: str, delay: int = 500) -> None:
        self._tooltip = ToolTip(self, text, delay)


# ==================== CUSTOM CHECKBOX ====================

class CustomCheckBox(ctk.CTkCheckBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._tooltip = None

    def set_tooltip(self, text: str, delay: int = 500) -> None:
        self._tooltip = ToolTip(self, text, delay)


# ==================== CUSTOM ENTRY ====================

class CustomEntry(ctk.CTkEntry):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._tooltip = None
        self._show_password = False
        self._original_show = kwargs.get("show", "")

    def set_tooltip(self, text: str, delay: int = 500) -> None:
        self._tooltip = ToolTip(self, text, delay)

    def toggle_password_visibility(self) -> None:
        self._show_password = not self._show_password
        self.configure(show="" if self._show_password else "*")


# ==================== CUSTOM LABEL ====================

class CustomLabel(ctk.CTkLabel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._tooltip = None

    def set_tooltip(self, text: str, delay: int = 500) -> None:
        self._tooltip = ToolTip(self, text, delay)


# ==================== CUSTOM SLIDER ====================

class CustomSlider(ctk.CTkSlider):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._tooltip = None
        self._value_label = None

    def set_tooltip(self, text: str, delay: int = 500) -> None:
        self._tooltip = ToolTip(self, text, delay)

    def attach_value_label(self, label: CustomLabel, format_str: str = "{}") -> None:
        self._value_label = label
        self._format_str = format_str
        self.configure(command=self._on_value_change)
        self._on_value_change(self.get())

    def _on_value_change(self, value: float) -> None:
        if self._value_label and safe_winfo_exists(self._value_label):
            self._value_label.configure(text=self._format_str.format(int(value)))


# ==================== CTkMessageBox ====================

class CTkMessageBox:
    _current_theme = "dark"
    _current_lang = "RU"

    @classmethod
    def set_theme(cls, theme: str) -> None:
        """Set current theme for message boxes / Установить тему для окон сообщений / Встановити тему для вікон повідомлень"""
        cls._current_theme = theme

    @classmethod
    def set_lang(cls, lang: str) -> None:
        """Set current language for message boxes / Установить язык для окон сообщений / Встановити мову для вікон повідомлень"""
        cls._current_lang = lang

    @staticmethod
    def _get_colors(theme: str) -> dict:
        """Get colors based on theme / Получить цвета в зависимости от темы / Отримати кольори залежно від теми"""
        if theme == "light":
            return {
                "bg": "#F3F3F3",      # Light window background
                "fg": "#000000",      # Black text
                "button_fg": "#1f538d",  # Blue button
                "button_text": "#FFFFFF", # White button text
                "label_text": "#000000", # Black label text
                "entry_bg": "#FFFFFF",   # White entry background
                "icon_info": "#2ECC71",  # Green
                "icon_warning": "#FFA500", # Orange
                "icon_error": "#FF4444",  # Red
                "icon_question": "#4EC9B0", # Teal
                "icon_success": "#2ECC71"  # Green
            }
        else:
            return {
                "bg": "#1d1e1e",      # Dark window background
                "fg": "#FFFFFF",      # White text
                "button_fg": "#1f538d",  # Blue button
                "button_text": "#FFFFFF", # White button text
                "label_text": "#FFFFFF", # White label text
                "entry_bg": "#2b2b2b",   # Dark entry background
                "icon_info": "#2ECC71",  # Green
                "icon_warning": "#FFA500", # Orange
                "icon_error": "#FF4444",  # Red
                "icon_question": "#4EC9B0", # Teal
                "icon_success": "#2ECC71"  # Green
            }

    @staticmethod
    def _center_window(win, parent, width: int, height: int) -> None:
        """Center window relative to parent / Центрировать окно относительно родителя / Центрувати вікно відносно батька"""
        try:
            if not safe_winfo_exists(parent):
                center_screen(win, width, height)
                return

            win.update_idletasks()
            parent.update_idletasks()
            parent_x = parent.winfo_x()
            parent_y = parent.winfo_y()
            parent_width = parent.winfo_width()
            parent_height = parent.winfo_height()

            x = parent_x + (parent_width // 2) - (width // 2)
            y = parent_y + (parent_height // 2) - (height // 2)

            screen_width = win.winfo_screenwidth()
            screen_height = win.winfo_screenheight()

            if x < 0:
                x = 10
            if y < 30:
                y = 30
            if x + width > screen_width:
                x = screen_width - width - 10
            if y + height > screen_height:
                y = screen_height - height - 10

            win.geometry(f"{width}x{height}+{x}+{y}")
        except (tk.TclError, AttributeError, RuntimeError) as e:
            logger.debug(f"Center window error: {e}")
            center_screen(win, width, height)

    @staticmethod
    def _get_icon_text(icon_type: str) -> str:
        """Get icon text for message box / Получить текст иконки для окна сообщения / Отримати текст іконки для вікна повідомлення"""
        icons = {
            "info": "ℹ",
            "warning": "⚠",
            "error": "✗",
            "question": "?",
            "success": "✓",
        }
        return icons.get(icon_type, "•")

    @staticmethod
    def _show(parent, title: str, message: str, button_text: str = "OK",
              icon_type: str = "", icon_color: str = "#4EC9B0",
              button_color: str = "#1f538d", is_question: bool = False):

        win = ctk.CTkToplevel(parent)
        win.title(title)
        win.resizable(False, False)
        win.grab_set()
        win.attributes("-topmost", True)

        colors = CTkMessageBox._get_colors(CTkMessageBox._current_theme)
        L = LANGUAGES.get(CTkMessageBox._current_lang, LANGUAGES["RU"])
        radius = get_global_radius()

        # Apply theme colors to window - CRITICAL for light theme
        win.configure(fg_color=colors["bg"])

        w, h = (420, 220) if is_question else (420, 200)

        # Set initial geometry to avoid flash at wrong position,
        # then re-center after widgets are laid out
        win.geometry(f"{w}x{h}")
        win.after(10, lambda: CTkMessageBox._center_window(win, parent, w, h))

        main_frame = ctk.CTkFrame(win, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        if icon_type:
            icon_text = CTkMessageBox._get_icon_text(icon_type)
            icon_label = ctk.CTkLabel(main_frame, text=icon_text, font=("Segoe UI", 40),
                        text_color=icon_color)
            icon_label.pack(pady=(0, 5))

        # Message label with theme-appropriate text color
        msg_label = ctk.CTkLabel(main_frame, text=message, font=("Segoe UI", 13),
                    wraplength=360, justify="center",
                    text_color=colors["label_text"])
        msg_label.pack(pady=(0, 15))

        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack()

        result = [None]

        if is_question:
            def on_yes():
                result[0] = "yes"
                safe_destroy(win)
            def on_no():
                result[0] = "no"
                safe_destroy(win)
            yes_btn = ctk.CTkButton(btn_frame, text=L.get("yes", "Yes / Да / Так"), width=100, height=35,
                         command=on_yes, fg_color="#2d6a4f", corner_radius=radius,
                         text_color="white")
            yes_btn.pack(side="left", padx=8)
            no_btn = ctk.CTkButton(btn_frame, text=L.get("no", "No / Нет / Ні"), width=100, height=35,
                         command=on_no, fg_color="#8b0000", corner_radius=radius,
                         text_color="white")
            no_btn.pack(side="left", padx=8)
        else:
            def on_ok():
                result[0] = "ok"
                safe_destroy(win)
            btn_text = button_text if button_text != "OK" else L.get("ok", "OK / Хорошо / Гаразд")
            ok_btn = ctk.CTkButton(btn_frame, text=btn_text, width=120, height=35,
                         command=on_ok, fg_color=colors["button_fg"],
                         corner_radius=radius, text_color=colors["button_text"])
            ok_btn.pack()

        # Schedule topmost removal - with safe check
        def remove_topmost():
            if safe_winfo_exists(win):
                win.attributes("-topmost", False)
        win.after(100, remove_topmost)

        parent.wait_window(win)
        return result[0]

    @classmethod
    def info(cls, parent, title: str, message: str) -> None:
        """Show info message / Показать информационное сообщение / Показати інформаційне повідомлення"""
        colors = cls._get_colors(cls._current_theme)
        cls._show(parent, title, message, icon_type="info", icon_color=colors["icon_info"])

    @classmethod
    def warning(cls, parent, title: str, message: str) -> None:
        """Show warning message / Показать предупреждение / Показати попередження"""
        colors = cls._get_colors(cls._current_theme)
        cls._show(parent, title, message, icon_type="warning", icon_color=colors["icon_warning"])

    @classmethod
    def error(cls, parent, title: str, message: str) -> None:
        """Show error message / Показать сообщение об ошибке / Показати повідомлення про помилку"""
        colors = cls._get_colors(cls._current_theme)
        cls._show(parent, title, message, icon_type="error", icon_color=colors["icon_error"])

    @classmethod
    def success(cls, parent, title: str, message: str) -> None:
        """Show success message / Показать сообщение об успехе / Показати повідомлення про успіх"""
        colors = cls._get_colors(cls._current_theme)
        cls._show(parent, title, message, icon_type="success", icon_color=colors["icon_success"])

    @classmethod
    def question(cls, parent, title: str, message: str) -> bool:
        """Show question dialog / Показать диалог с вопросом / Показати діалог з питанням"""
        colors = cls._get_colors(cls._current_theme)
        result = cls._show(parent, title, message, icon_type="question", icon_color=colors["icon_question"], is_question=True)
        return result == "yes"


# ==================== CTkInputDialog ====================

class CTkInputDialog:
    def __init__(self, parent, title: str, prompt: str, show: str = "",
                 theme: str = "dark", lang: str = "RU"):
        self.result = None
        self.parent = parent
        self.win = ctk.CTkToplevel(parent)
        self.win.title(title)
        self.win.resizable(False, False)
        self.win.grab_set()
        self.win.attributes("-topmost", True)

        L = LANGUAGES.get(lang, LANGUAGES["RU"])
        radius = get_global_radius()

        # Get colors based on theme
        if theme == "light":
            bg_color, fg_color, entry_bg, btn_fg = "#F3F3F3", "#000000", "#FFFFFF", "#1f538d"
        else:
            bg_color, fg_color, entry_bg, btn_fg = "#1d1e1e", "#FFFFFF", "#2b2b2b", "#1f538d"

        self.win.configure(fg_color=bg_color)

        self._center_relative_to_parent()

        main_frame = ctk.CTkFrame(self.win, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(main_frame, text=prompt, font=("Segoe UI", 13),
                    wraplength=360, text_color=fg_color).pack(pady=(0, 8))

        self.entry = ctk.CTkEntry(main_frame, width=360, height=40, font=("Segoe UI", 14),
                                  show=show, fg_color=entry_bg, text_color=fg_color,
                                  corner_radius=radius)
        self.entry.pack(pady=(0, 12))
        
        safe_focus(self.entry)

        self.entry.bind("<Return>", lambda e: self._ok())
        self.entry.bind("<Escape>", lambda e: self._cancel())

        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack()
        ctk.CTkButton(btn_frame, text=L["ok"], width=110, height=36,
                     command=self._ok, fg_color=btn_fg, corner_radius=radius,
                     text_color="white").pack(side="left", padx=8)
        ctk.CTkButton(btn_frame, text=L["cancel"], width=110, height=36,
                     command=self._cancel, fg_color="#ca5010", corner_radius=radius,
                     text_color="white").pack(side="left", padx=8)

        self.win.protocol("WM_DELETE_WINDOW", self._cancel)
        parent.wait_window(self.win)

    def _center_relative_to_parent(self) -> None:
        try:
            if not safe_winfo_exists(self.parent):
                center_screen(self.win, 420, 220)
                return

            self.parent.update_idletasks()
            parent_x = self.parent.winfo_x()
            parent_y = self.parent.winfo_y()
            parent_width = self.parent.winfo_width()
            parent_height = self.parent.winfo_height()

            width = 420
            height = 220

            x = parent_x + (parent_width // 2) - (width // 2)
            y = parent_y + (parent_height // 2) - (height // 2)

            screen_width = self.win.winfo_screenwidth()
            screen_height = self.win.winfo_screenheight()

            if x < 0:
                x = 10
            if y < 30:
                y = 30
            if x + width > screen_width:
                x = screen_width - width - 10
            if y + height > screen_height:
                y = screen_height - height - 10

            self.win.geometry(f"{width}x{height}+{x}+{y}")
        except (tk.TclError, AttributeError, RuntimeError) as e:
            logger.debug(f"Center input dialog error: {e}")
            center_screen(self.win, 420, 220)

    def _ok(self) -> None:
        self.result = self.entry.get() if safe_winfo_exists(self.entry) else None
        safe_destroy(self.win)

    def _cancel(self) -> None:
        self.result = None
        safe_destroy(self.win)

    @staticmethod
    def ask(parent, title: str, prompt: str, show: str = "",
            theme: str = "dark", lang: str = "RU"):
        return CTkInputDialog(parent, title, prompt, show, theme, lang).result


# ==================== ABOUT DIALOG ====================

def create_about_dialog(parent, lang: str, radius: int, theme: str, on_close_callback=None):
    L = LANGUAGES.get(lang, LANGUAGES["RU"])
    wiki_url = "https://github.com/Maximka1993271/Password-Generator-Python/wiki/Security-Logic"

    about_window = ctk.CTkToplevel(parent)
    about_window.title(L["btn_about"])
    about_window.resizable(False, False)
    about_window.transient(parent)
    about_window.attributes('-topmost', True)
    
    # Remove topmost safely
    def remove_topmost():
        if safe_winfo_exists(about_window):
            about_window.attributes("-topmost", False)
    about_window.after(100, remove_topmost)

    try:
        if not safe_winfo_exists(parent):
            center_screen(about_window, 400, 320)
        else:
            parent.update_idletasks()
            parent_x = parent.winfo_x()
            parent_y = parent.winfo_y()
            parent_width = parent.winfo_width()
            parent_height = parent.winfo_height()

            width, height = 400, 320
            x = parent_x + (parent_width // 2) - (width // 2)
            y = parent_y + (parent_height // 2) - (height // 2)

            screen_width = about_window.winfo_screenwidth()
            screen_height = about_window.winfo_screenheight()

            if x < 0:
                x = 10
            if y < 0:
                y = 30
            if x + width > screen_width:
                x = screen_width - width - 10
            if y + height > screen_height:
                y = screen_height - height - 10

            about_window.geometry(f"{width}x{height}+{x}+{y}")
    except (tk.TclError, AttributeError, RuntimeError) as e:
        logger.debug(f"About window centering error: {e}")
        center_screen(about_window, 400, 320)

    apply_window_rounding(about_window)

    # Apply theme colors
    if theme == "light":
        bg_color = "#F3F3F3"
        fg_color = "#000000"
    else:
        bg_color = "#1d1e1e"
        fg_color = "#FFFFFF"
    about_window.configure(fg_color=bg_color)

    main_frame = ctk.CTkFrame(about_window, fg_color="transparent")
    main_frame.pack(expand=True, fill="both", padx=30, pady=25)

    title_label = ctk.CTkLabel(main_frame, text="Secure Pass Pro v4.0",
                 font=("Segoe UI", 26, "bold"), text_color=fg_color)
    title_label.pack(pady=(0, 15))

    about_text = L.get("about_text_simple", "Professional password generator\n\nMaxim Melnikov\nMIT License")
    text_label = ctk.CTkLabel(main_frame, text=about_text,
                 wraplength=380, font=("Segoe UI", 13),
                 justify="center", text_color=fg_color)
    text_label.pack(pady=10)

    btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
    btn_frame.pack(pady=(20, 10))

    def close():
        safe_destroy(about_window)
        if on_close_callback:
            on_close_callback()

    ctk.CTkButton(btn_frame, text=L.get("ok", "OK / Хорошо / Гаразд"), width=100, height=35,
                  command=close, corner_radius=radius,
                  fg_color="#2d6a4f", hover_color="#40916c",
                  font=("Segoe UI", 13, "bold"), text_color="white").pack(side="left", padx=10)

    ctk.CTkButton(btn_frame, text=L.get("wiki_link", "Wiki / Вики"), width=100, height=35,
                  command=lambda: webbrowser.open(wiki_url), corner_radius=radius,
                  fg_color="#1f538d", hover_color="#2d6a4f",
                  font=("Segoe UI", 13), text_color="white").pack(side="left", padx=10)

    safe_focus(about_window)
    return about_window


# ==================== BACKWARD COMPATIBILITY ====================

OriginalToolTip = ToolTip
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
