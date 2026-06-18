"""
<<<<<<< HEAD
Dialogs mixin - Database window (wrapper for backward compatibility)
Миксин диалогов - Окно базы данных (обертка для обратной совместимости)
Міксин діалогів - Вікно бази даних (обгортка для зворотної сумісності)

Объединяет все разделенные части в один класс для обратной совместимости.
"""

from gui.mixins.dialogs_db_core import DialogsDBCoreMixin
from gui.mixins.dialogs_db_actions import DialogsDBActionsMixin
from gui.mixins.dialogs_db_bulk import DialogsDBBulkMixin
from gui.mixins.dialogs_db_extra import DialogsDBExtraMixin


class DialogsDBMixin(
    DialogsDBCoreMixin,
    DialogsDBActionsMixin,
    DialogsDBBulkMixin,
    DialogsDBExtraMixin
):
    """
    Mixin class for database dialog window (unified from split modules)

    Класс-миксин для окна базы данных (объединенный из разделенных модулей)
    Клас-міксин для вікна бази даних (об'єднаний з розділених модулів)
    """
    pass


__all__ = ['DialogsDBMixin']
=======
Dialogs mixin - Database window (Password vault) with extended fields
Миксин диалогов - Окно базы данных с поддержкой новых полей
Добавлены: url, username, email, category, favorite
ПОЛНОСТЬЮ БЕЗ СЕРЫХ ФРЕЙМОВ И ПОДЛОЖЕК, С ПОДДЕРЖКОЙ 3 ЯЗЫКОВ (EN, RU, UA)
Ширина окна и кнопок оптимизирована под длинный текст.
Исправлено появление окна под главным интерфейсом и отображение длинных строк сортировки.
"""

import os
import sqlite3
import tkinter as tk
import customtkinter as ctk
from typing import Dict, Any, List, Optional
from utils.logger import get_logger
from gui.dialogs import CTkMessageBox
from Langs.lang import LANGUAGES
from utils.helpers import set_window_icon, apply_window_rounding
from gui.mixins.dialogs_helpers import _setup_window_style, _get_colors_for_theme, _center_window_relative_to_parent

logger = get_logger("dialogs")


class DialogsDBMixin:
    """Mixin for database dialog window with extended fields support"""

    def _show_db_window(self) -> None:
        """Show password database window with extended fields support"""
        L = LANGUAGES.get(self.current_lang, LANGUAGES.get("EN", LANGUAGES.get("RU")))
        colors = _get_colors_for_theme(self._get_actual_theme())
        radius = self.current_radius

        if self.db_window and self.db_window.winfo_exists():
            try:
                self.db_window.lift()
                self.db_window.focus_force()
            except tk.TclError:
                self.db_window = None
                self._show_db_window()
            return

        self.db_window = ctk.CTkToplevel(self)
        self.db_window.title(L.get("db_title", "Password Vault / База данных / База даних"))
        self.db_window.resizable(True, True)
        
        # Увеличили базовую ширину окна до 1150, чтобы уместить длинную плашку сортировки
        self.db_window.minsize(1150, 700)

        try:
            _setup_window_style(self.db_window)
        except (AttributeError, OSError) as e:
            logger.debug(f"Setup window style error: {e}")

        try:
            apply_window_rounding(self.db_window)
        except (AttributeError, OSError) as e:
            logger.debug(f"Window rounding error: {e}")

        try:
            self._center_window_relative_to_parent(self.db_window, 1150, 700)
        except (tk.TclError, AttributeError) as e:
            logger.debug(f"Center window error: {e}")
            self.db_window.geometry("1150x700")

        self.db_window.configure(fg_color=colors["bg"])
        self.db_window.protocol("WM_DELETE_WINDOW", self._close_db_window)

        # Store references
        self._db_scroll_frame = None
        self._db_search_var = None
        self._db_count_label = None
        self._db_category_filter_var = None
        self._db_show_favorites_var = None
        self._db_sort_var = None

        # Header
        header_frame = ctk.CTkFrame(self.db_window, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(15, 5))

        ctk.CTkLabel(header_frame, text=L.get("db_title", "Password Vault / База данных / База даних"),
                    font=("Segoe UI", 22, "bold"), text_color=colors["label_text"]).pack(anchor="center")

        ctk.CTkFrame(self.db_window, height=2, fg_color="#2d6a4f").pack(fill="x", padx=20, pady=(5, 15))

        # Top panel
        top_panel = ctk.CTkFrame(self.db_window, fg_color="transparent")
        top_panel.pack(fill="x", padx=20, pady=(0, 10))

        # Search row
        search_frame = ctk.CTkFrame(top_panel, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(search_frame, text=L.get("db_search", "Search / Поиск / Пошук") + ":", 
                    font=("Segoe UI", 13, "bold"), text_color=colors["label_text"]).pack(side="left", padx=(0, 10))

        search_var = tk.StringVar()
        self._db_search_var = search_var
        
        placeholder = L.get("db_search_placeholder", "Search by label, password, URL, username, email...")
        search_entry = ctk.CTkEntry(search_frame, textvariable=search_var, height=36,
                                    font=("Segoe UI", 13), fg_color=colors["entry_bg"],
                                    text_color=colors["fg"], corner_radius=radius,
                                    placeholder_text=placeholder)
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 15))

        def on_search(*args):
            try:
                self._refresh_db_window()
            except (tk.TclError, sqlite3.Error, RuntimeError) as e:
                logger.error(f"Search error: {e}")

        try:
            search_var.trace_add("write", on_search)
        except AttributeError:
            search_var.trace("w", on_search)

        # Filter row
        filter_frame = ctk.CTkFrame(top_panel, fg_color="transparent")
        filter_frame.pack(fill="x", pady=(0, 10))

        # Category filter
        ctk.CTkLabel(filter_frame, text=L.get("db_category_filter", "Category / Категория / Категорія") + ":", 
                    font=("Segoe UI", 13, "bold"), text_color=colors["label_text"]).pack(side="left", padx=(0, 10))

        category_var = tk.StringVar(value="")
        self._db_category_filter_var = category_var
        
        from storage.database import PasswordDB
        categories = PasswordDB.get_categories()
        category_options = [""] + categories
        category_menu = ctk.CTkOptionMenu(filter_frame, values=category_options, variable=category_var,
                                          width=150, font=("Segoe UI", 12), corner_radius=radius)
        category_menu.pack(side="left", padx=(0, 15))

        # Favorite filter checkbox
        show_favorites_var = tk.BooleanVar(value=False)
        self._db_show_favorites_var = show_favorites_var
        fav_check = ctk.CTkCheckBox(filter_frame, text=L.get("db_favorites_only", "Favorites only / Только избранные / Тільки обрані"),
                                     variable=show_favorites_var, font=("Segoe UI", 12))
        fav_check.pack(side="left", padx=(0, 15))

        # Sort option
        ctk.CTkLabel(filter_frame, text=L.get("db_sort", "Sort / Сортировка / Сортування") + ":", 
                    font=("Segoe UI", 13, "bold"), text_color=colors["label_text"]).pack(side="left", padx=(15, 10))

        sort_var = tk.StringVar(value="favorite_desc")
        self._db_sort_var = sort_var
        sort_options = [
            (L.get("db_sort_favorite", "Favorites first / Сначала избранные / Спочатку обрані"), "favorite_desc"),
            (L.get("db_sort_date_desc", "Newest first / Сначала новые / Спочатку нові"), "date_desc"),
            (L.get("db_sort_date_asc", "Oldest first / Сначала старые / Спочатку старі"), "date_asc"),
            (L.get("db_sort_label_asc", "Label A-Z / Имя А-Я / Назва А-Я"), "label_asc"),
            (L.get("db_sort_label_desc", "Label Z-A / Имя Я-А / Назва Я-А"), "label_desc"),
            (L.get("db_sort_category", "By category / По категориям / За категоріями"), "category_asc"),
        ]
        
        # УВЕЛИЧЕНО ДО 480 ПИКСЕЛЕЙ — теперь трехъязычная строка влезет с большим запасом
        sort_menu = ctk.CTkOptionMenu(filter_frame, values=[opt[0] for opt in sort_options], 
                                       variable=sort_var, width=480, font=("Segoe UI", 12), 
                                       corner_radius=radius, command=lambda x: self._refresh_db_window())
        sort_menu.pack(side="left", padx=(10, 0))

        # Save current password button
        def do_save_current() -> None:
            try:
                pwd = None
                if hasattr(self, 'entry_res') and self.entry_res:
                    try:
                        pwd = self.entry_res.get()
                    except tk.TclError:
                        pass

                if not pwd and hasattr(self, 'master') and hasattr(self.master, 'entry_res'):
                    try:
                        pwd = self.master.entry_res.get()
                    except (AttributeError, tk.TclError):
                        pass

                if not pwd:
                    CTkMessageBox.warning(self.db_window, L.get("db_title", "Password Vault"),
                                         L.get("db_no_pass", "Generate a password first! / Сначала создайте пароль! / Спочатку створить пароль!"))
                    return

                import datetime
                label = f"Auto {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

                from storage.database import PasswordDB
                PasswordDB.save(label, pwd)
                CTkMessageBox.info(self.db_window, L.get("db_title", "Password Vault"),
                                  L.get("db_saved", "Password saved! / Пароль сохранен! / Пароль збережено!"))
                search_var.set("")
                category_var.set("")
                show_favorites_var.set(False)
                self._refresh_db_window()
                logger.info("Password saved to database")

            except sqlite3.Error as e:
                logger.error(f"Database error saving password: {e}")
                CTkMessageBox.error(self.db_window, L.get("err_title", "Error"), f"{L.get('err_database', 'Database error')}: {e}")
            except (AttributeError, TypeError, OSError, IOError) as e:
                logger.error(f"Error saving password: {e}")
                CTkMessageBox.error(self.db_window, L.get("err_title", "Error"), f"{L.get('err_save', 'Save error')}: {e}")

        save_btn = ctk.CTkButton(
            top_panel,
            text=L.get("db_save_current", "Save current password / Сохранить текущий пароль / Зберегти поточний пароль"),
            width=220,
            height=36,
            fg_color="#1a6b5a",
            hover_color="#2da882",
            font=("Segoe UI", 13, "bold"),
            corner_radius=radius,
            command=do_save_current
        )
        save_btn.pack(anchor="e", pady=(5, 0))

        # Export/Import buttons
        buttons_row = ctk.CTkFrame(self.db_window, fg_color="transparent")
        buttons_row.pack(fill="x", padx=20, pady=(0, 15))

        def do_export() -> None:
            try:
                from utils.export import DataExporter
                from storage.database import PasswordDB
                passwords = PasswordDB.get_all()
                if not passwords:
                    CTkMessageBox.warning(self.db_window, L.get("export_title", "Export"),
                                         L.get("export_no_data", "No data to export / Нет данных для экспорта / Немає даних для експорту"))
                    return
                DataExporter.show_export_dialog(passwords, self.db_window, self.current_lang)
            except ImportError as e:
                logger.error(f"Export module import error: {e}")
                CTkMessageBox.error(self.db_window, L.get("err_title", "Error"), f"Export module not available: {e}")
            except (sqlite3.Error, OSError, IOError) as e:
                logger.error(f"Export error: {e}")
                CTkMessageBox.error(self.db_window, L.get("err_title", "Error"), str(e))

        def do_import() -> None:
            try:
                from utils.import_passwords import PasswordImporter
                PasswordImporter.import_all(self.db_window, self.current_lang)
                self._refresh_db_window()
            except ImportError as e:
                logger.error(f"Import module import error: {e}")
                CTkMessageBox.error(self.db_window, L.get("err_title", "Error"), f"Import module not available: {e}")
            except (sqlite3.Error, OSError, IOError, ValueError) as e:
                logger.error(f"Import error: {e}")
                CTkMessageBox.error(self.db_window, L.get("err_title", "Error"), str(e))

        export_btn = ctk.CTkButton(
            buttons_row,
            text=L.get("export_title", "Export / Экспорт / Експорт"),
            command=do_export,
            fg_color="#9C27B0",
            hover_color="#BA68C8",
            width=160,
            height=38,
            corner_radius=radius,
            font=("Segoe UI", 13, "bold")
        )
        export_btn.pack(side="left", padx=(0, 15))

        import_btn = ctk.CTkButton(
            buttons_row,
            text=L.get("import_title", "Import / Импорт / Импорт"),
            command=do_import,
            fg_color="#FF9800",
            hover_color="#FFB74D",
            width=160,
            height=38,
            corner_radius=radius,
            font=("Segoe UI", 13, "bold")
        )
        import_btn.pack(side="left", padx=(0, 15))

        def do_cloud_sync() -> None:
            self._show_cloud_sync_dialog()

        sync_btn = ctk.CTkButton(
            buttons_row,
            text=L.get("sync_title", "☁ Sync / Синхронизация / Синхронізація"),
            command=do_cloud_sync,
            fg_color="#1565C0",
            hover_color="#1976D2",
            width=160,
            height=38,
            corner_radius=radius,
            font=("Segoe UI", 13, "bold")
        )
        sync_btn.pack(side="left")

        # Counter
        count_lbl = ctk.CTkLabel(self.db_window, text="", font=("Segoe UI", 12), text_color="gray")
        count_lbl.pack(anchor="w", padx=20, pady=(0, 5))
        self._db_count_label = count_lbl

        # Скролл контейнер под цвет фона окна (фикс серого артефакта)
        scroll_frame = ctk.CTkScrollableFrame(self.db_window, fg_color=colors["bg"])
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        self._db_scroll_frame = scroll_frame

        # Close button
        close_btn = ctk.CTkButton(
            self.db_window,
            text=L.get("close", "Close / Закрыть / Закрити"),
            width=140,
            height=38,
            fg_color="#ca5010",
            hover_color="#e05a1a",
            font=("Segoe UI", 13, "bold"),
            corner_radius=radius,
            command=self._close_db_window
        )
        close_btn.pack(pady=(0, 15))

        self._refresh_db_window()

        # Фикс появления окна на переднем плане
        try:
            self.db_window.lift()
            self.db_window.focus_force()
            self.db_window.attributes("-topmost", True)
            self.db_window.after(100, lambda: self.db_window.attributes("-topmost", False) if self.db_window and self.db_window.winfo_exists() else None)
        except (tk.TclError, AttributeError):
            pass

    def _refresh_db_window(self) -> None:
        """Refresh database window content with filters"""
        from storage.database import PasswordDB
        from Langs.lang import LANGUAGES
        
        L = LANGUAGES.get(self.current_lang, LANGUAGES.get("EN", LANGUAGES.get("RU")))
        
        scroll_frame = getattr(self, '_db_scroll_frame', None)
        search_var = getattr(self, '_db_search_var', None)
        count_lbl = getattr(self, '_db_count_label', None)
        category_filter = getattr(self, '_db_category_filter_var', None)
        show_favorites = getattr(self, '_db_show_favorites_var', None)
        sort_by = getattr(self, '_db_sort_var', None)
        
        if scroll_frame is None or not scroll_frame.winfo_exists():
            return
        
        for w in scroll_frame.winfo_children():
            try:
                w.destroy()
            except tk.TclError:
                pass

        query = search_var.get().strip() if search_var else ""
        category = category_filter.get().strip() if category_filter else ""
        show_fav = show_favorites.get() if show_favorites else False
        sort_value = sort_by.get() if sort_by else "favorite_desc"
        
        sort_key = "favorite_desc"
        if "date_desc" in sort_value or "новые" in sort_value or "нові" in sort_value:
            sort_key = "date_desc"
        elif "date_asc" in sort_value or "старые" in sort_value or "старі" in sort_value:
            sort_key = "date_asc"
        elif "label_asc" in sort_value or "А-Я" in sort_value:
            sort_key = "label_asc"
        elif "label_desc" in sort_value or "Я-А" in sort_value:
            sort_key = "label_desc"
        elif "category" in sort_value or "категори" in sort_value:
            sort_key = "category_asc"

        try:
            if query:
                records = PasswordDB.search(query)
            elif category:
                records = PasswordDB.get_by_category(category)
            elif show_fav:
                records = PasswordDB.get_favorites()
            else:
                records = PasswordDB.get_sorted(sort_key)
        except (sqlite3.Error, ValueError, TypeError, OSError) as e:
            logger.error(f"DB access error: {e}")
            if count_lbl:
                count_lbl.configure(text=L.get("db_count", "Records: {0}").format(0))
            return

        if count_lbl:
            count_lbl.configure(text=L.get("db_count", "Records / Записей / Записів: {0}").format(len(records)))

        if not records:
            ctk.CTkLabel(scroll_frame, text=L.get("db_empty", "Vault is empty / База пуста / База порожня"),
                        font=("Segoe UI", 16), text_color="gray").pack(pady=50)
            return

        colors = _get_colors_for_theme(self._get_actual_theme())
        radius = self.current_radius

        for rec in records:
            try:
                card = ctk.CTkFrame(scroll_frame, fg_color="transparent")
                card.pack(fill="x", pady=8, padx=5)
                card.columnconfigure(0, weight=1)
                card.columnconfigure(1, weight=0)

                info_frame = ctk.CTkFrame(card, fg_color="transparent")
                info_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=2)

                label_row = ctk.CTkFrame(info_frame, fg_color="transparent")
                label_row.pack(anchor="w", fill="x", pady=(2, 4))

                def make_toggle_favorite(rid=rec["id"]) -> None:
                    from storage.database import PasswordDB
                    try:
                        PasswordDB.toggle_favorite(rid)
                        self._refresh_db_window()
                    except sqlite3.Error:
                        pass

                is_fav = rec.get("favorite", 0) == 1
                fav_btn = ctk.CTkButton(
                    label_row,
                    text="★" if is_fav else "☆",
                    width=35,
                    height=35,
                    font=("Segoe UI", 18, "bold"),
                    fg_color="#FFD700" if is_fav else "transparent",
                    text_color="#5a3e00" if is_fav else "#FFD700",
                    border_color="#FFD700",
                    border_width=1,
                    hover_color="#FFC800" if is_fav else "#333333",
                    corner_radius=radius,
                    command=make_toggle_favorite
                )
                fav_btn.pack(side="left", padx=(0, 12))

                label_text = rec["label"] if rec["label"] else f"{L.get('db_no_label', 'No label')} #{rec['id']}"
                label_color = "#FFD700" if is_fav else colors["label_text"]
                ctk.CTkLabel(label_row, text=label_text, font=("Segoe UI", 15, "bold"),
                            text_color=label_color, anchor="w").pack(side="left", fill="x", expand=True)

                # Password row with show/hide toggle
                pwd_row = ctk.CTkFrame(info_frame, fg_color="transparent")
                pwd_row.pack(anchor="w", fill="x", pady=2)

                _pwd_hidden = [True]
                _masked = "●" * min(len(rec["password"]), 12)
                pwd_lbl = ctk.CTkLabel(pwd_row, text=_masked, font=("Consolas", 14),
                                       text_color="#4EC9B0", anchor="w")
                pwd_lbl.pack(side="left")

                def make_toggle_pwd(lbl=pwd_lbl, p=rec["password"], state=_pwd_hidden):
                    if state[0]:
                        lbl.configure(text=p)
                        state[0] = False
                        eye_btn.configure(text="🙈")
                    else:
                        lbl.configure(text="●" * min(len(p), 12))
                        state[0] = True
                        eye_btn.configure(text="👁")

                eye_btn = ctk.CTkButton(
                    pwd_row, text="👁", width=28, height=28,
                    font=("Segoe UI", 14), fg_color="transparent",
                    hover_color="#333333", text_color="#888888",
                    corner_radius=radius, command=make_toggle_pwd
                )
                eye_btn.pack(side="left", padx=(6, 0))

                ext_info_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
                ext_info_frame.pack(anchor="w", fill="x", pady=2)

                category_value = rec.get("category", "")
                if category_value and category_value.strip():
                    cat_title = L.get("db_edit_category", "Category / Категория / Категорія")
                    ctk.CTkLabel(ext_info_frame, text=f"{cat_title}: {category_value}", 
                                font=("Segoe UI", 11, "bold"), text_color="#e2a145", anchor="w").pack(anchor="w", pady=1)

                info_row = ctk.CTkFrame(ext_info_frame, fg_color="transparent")
                info_row.pack(anchor="w", fill="x", pady=1)

                # ДАТА ДОБАВЛЕНА СЮДА: Автоматическое выравнивание в строке метаданных
                ctk.CTkLabel(info_row, text=f"📅 {rec['created']}", font=("Segoe UI", 11),
                            text_color="gray").pack(side="left", padx=(0, 12))

                if rec.get("url"):
                    raw_url = rec["url"]
                    display_url = (raw_url[:40] + '...') if len(raw_url) > 40 else raw_url
                    ctk.CTkLabel(info_row, text=f"URL: {display_url}", font=("Segoe UI", 11),
                                text_color="#888888").pack(side="left", padx=(0, 12))

                if rec.get("username"):
                    ctk.CTkLabel(info_row, text=f"Login: {rec['username'][:30]}", font=("Segoe UI", 11),
                                text_color="#888888").pack(side="left", padx=(0, 12))

                if rec.get("email"):
                    raw_email = rec["email"]
                    display_email = (raw_email[:30] + '...') if len(raw_email) > 30 else raw_email
                    ctk.CTkLabel(info_row, text=f"Email: {display_email}", font=("Segoe UI", 11),
                                text_color="#888888").pack(side="left", padx=(0, 12))

                btn_frame = ctk.CTkFrame(card, fg_color="transparent")
                btn_frame.grid(row=0, column=1, sticky="e", padx=10, pady=5)

                def make_copy(p=rec["password"]) -> None:
                    try:
                        self.clipboard_clear()
                        self.clipboard_append(p)
                        self.update()
                        CTkMessageBox.info(self.db_window, L.get("db_title", "Password Vault"), L.get("copied", "Copied!"))
                    except (tk.TclError, OSError):
                        pass

                def make_delete(rid=rec["id"]) -> None:
                    from storage.database import PasswordDB
                    msg = L.get("db_del_confirm", "Delete this record? / Удалить запись? / Видалити запис?")
                    if CTkMessageBox.question(self.db_window, L.get("db_title", "Password Vault"), msg):
                        try:
                            PasswordDB.delete(rid)
                            self._refresh_db_window()
                        except sqlite3.Error:
                            pass

                def make_edit(r=rec) -> None:
                    self._open_edit_dialog(r)

                def make_copy_url(u=rec.get("url", "")) -> None:
                    if not u:
                        CTkMessageBox.info(self.db_window,
                            L.get("db_title", "Password Vault"),
                            L.get("db_no_url", "URL not set / URL не задан / URL не вказано"))
                        return
                    try:
                        self.clipboard_clear()
                        self.clipboard_append(u)
                        self.update()
                        CTkMessageBox.info(self.db_window,
                            L.get("db_title", "Password Vault"),
                            L.get("copied", "Copied!"))
                    except (tk.TclError, OSError):
                        pass

                def make_copy_username(u=rec.get("username", "") or rec.get("email", "")) -> None:
                    if not u:
                        CTkMessageBox.info(self.db_window,
                            L.get("db_title", "Password Vault"),
                            L.get("db_no_username", "Username not set / Логин не задан / Логін не вказано"))
                        return
                    try:
                        self.clipboard_clear()
                        self.clipboard_append(u)
                        self.update()
                        CTkMessageBox.info(self.db_window,
                            L.get("db_title", "Password Vault"),
                            L.get("copied", "Copied!"))
                    except (tk.TclError, OSError):
                        pass

                def make_autotype(p=rec["password"]) -> None:
                    try:
                        from utils.autotype import AutoType
                        self.db_window.withdraw()
                        import time; time.sleep(0.4)
                        ok = AutoType.clipboard_paste(p, clear_after=15, do_paste=True)
                        self.db_window.deiconify()
                        if not ok:
                            CTkMessageBox.warning(self.db_window,
                                L.get("autotype_title", "Auto-Type"),
                                L.get("autotype_fail", "Auto-type error / Ошибка автовставки / Помилка автовведення"))
                    except ImportError:
                        CTkMessageBox.warning(self.db_window,
                            L.get("autotype_title", "Auto-Type"),
                            L.get("autotype_no_support", "Auto-type not available on this system"))
                    except (tk.TclError, OSError, RuntimeError) as e:
                        logger.error(f"Auto-type error: {e}")

                btn_w = 135
                btn_h = 34
                btn_font = ("Segoe UI", 11, "bold")

                actions_row = ctk.CTkFrame(btn_frame, fg_color="transparent")
                actions_row.pack(fill="x")

                ctk.CTkButton(
                    actions_row, text=L.get("db_copy", "Copy / Копировать / Копіювати"), 
                    width=btn_w, height=btn_h, font=btn_font, fg_color="#107c10", 
                    hover_color="#159e15", text_color="white", corner_radius=radius, command=make_copy
                ).pack(side="left", padx=(0, 6))
                
                ctk.CTkButton(
                    actions_row, text=L.get("db_edit", "Edit / Изменить / Редагувати"), 
                    width=btn_w, height=btn_h, font=btn_font, fg_color="#0078d4", 
                    hover_color="#1a92ec", text_color="white", corner_radius=radius, command=make_edit
                ).pack(side="left", padx=(0, 6))
                
                ctk.CTkButton(
                    actions_row, text=L.get("db_delete", "Delete / Удалить / Видалити"),
                    width=btn_w, height=btn_h, font=btn_font, fg_color="#8b0000",
                    hover_color="#b30000", text_color="white", corner_radius=radius, command=make_delete
                ).pack(side="left", padx=(0, 6))

                # ── Extra action buttons (new row) ──────────────────────────
                if rec.get("url") or rec.get("username") or rec.get("email"):
                    extra_row = ctk.CTkFrame(btn_frame, fg_color="transparent")
                    extra_row.pack(fill="x", pady=(4, 0))

                    if rec.get("url"):
                        ctk.CTkButton(
                            extra_row,
                            text=L.get("db_copy_url", "🌐 Copy URL"),
                            width=btn_w, height=btn_h, font=btn_font,
                            fg_color="#5c4a8a", hover_color="#7a61b5",
                            text_color="white", corner_radius=radius,
                            command=make_copy_url
                        ).pack(side="left", padx=(0, 6))

                    if rec.get("username") or rec.get("email"):
                        ctk.CTkButton(
                            extra_row,
                            text=L.get("db_copy_username", "👤 Copy Login"),
                            width=btn_w, height=btn_h, font=btn_font,
                            fg_color="#2d6a8a", hover_color="#3a86b0",
                            text_color="white", corner_radius=radius,
                            command=make_copy_username
                        ).pack(side="left", padx=(0, 6))

                    ctk.CTkButton(
                        extra_row,
                        text=L.get("autotype_btn", "⌨ Auto-Type"),
                        width=btn_w, height=btn_h, font=btn_font,
                        fg_color="#1a5c3a", hover_color="#217a4e",
                        text_color="white", corner_radius=radius,
                        command=make_autotype
                    ).pack(side="left")

            except (tk.TclError, KeyError, ValueError) as e:
                logger.error(f"Error rendering record: {e}")
                continue

    def _open_edit_dialog(self, rec: Dict[str, Any]) -> None:
        """Open edit dialog for a record with extended fields"""
        L = LANGUAGES.get(self.current_lang, LANGUAGES.get("EN", LANGUAGES.get("RU")))
        colors = _get_colors_for_theme(self._get_actual_theme())
        radius = self.current_radius

        dlg = ctk.CTkToplevel(self.db_window)
        dlg.title(L.get("db_edit_title", "Edit / Редактирование / Редагування"))
        dlg.geometry("550x600")
        dlg.resizable(False, False)
        dlg.transient(self.db_window)
        dlg.grab_set()
        dlg.attributes("-topmost", True)

        try:
            _setup_window_style(dlg)
            apply_window_rounding(dlg)
            self._center_window_relative_to_parent(dlg, 550, 600)
        except (tk.TclError, AttributeError, OSError):
            dlg.geometry("550x600")

        dlg.configure(fg_color=colors["bg"])

        ctk.CTkLabel(dlg, text=L.get("db_edit_title", "Edit / Редактирование / Редагування"),
                    font=("Segoe UI", 18, "bold"), text_color=colors["label_text"]).pack(pady=(15, 10))

        ctk.CTkFrame(dlg, height=2, fg_color="#2d6a4f").pack(fill="x", padx=20, pady=(0, 15))

        scroll_frame = ctk.CTkScrollableFrame(dlg, fg_color="transparent", height=450)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)

        fields = [
            ("db_edit_label", "Label / Метка / Мітка", "label", lbl_var := tk.StringVar(value=rec["label"]), "Segoe UI"),
            ("db_edit_pass", "Password / Пароль / Пароль", "password", pwd_var := tk.StringVar(), "Consolas"),
            ("db_edit_url", "URL / Сайт / Сайт", "url", url_var := tk.StringVar(value=rec.get("url", ""))),
            ("db_edit_username", "Username / Логин / Логін", "username", user_var := tk.StringVar(value=rec.get("username", ""))),
            ("db_edit_email", "Email", "email", email_var := tk.StringVar(value=rec.get("email", ""))),
            ("db_edit_category", "Category / Категория / Категорія", "category", cat_var := tk.StringVar(value=rec.get("category", "")))
        ]

        for key, default_text, db_key, var, *font_family in fields:
            font_name = font_family[0] if font_family else "Segoe UI"
            f_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            f_frame.pack(fill="x", pady=5)
            
            ctk.CTkLabel(f_frame, text=L.get(key, default_text) + ":", 
                        font=("Segoe UI", 13), text_color=colors["label_text"], width=110, anchor="w").pack(side="left")
            
            entry = ctk.CTkEntry(f_frame, textvariable=var, width=340, height=35,
                                font=(font_name, 13), fg_color=colors["entry_bg"],
                                text_color=colors["fg"], corner_radius=radius)
            if db_key == "password":
                entry.configure(show="*")
            entry.pack(side="left", padx=(10, 0), fill="x", expand=True)

        fav_var = tk.BooleanVar(value=rec.get("favorite", 0) == 1)
        ctk.CTkCheckBox(scroll_frame, text=L.get("db_edit_favorite", "Favorite / Избранное / Обране"),
                        variable=fav_var, font=("Segoe UI", 13)).pack(anchor="w", pady=10)

        notes_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        notes_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(notes_frame, text=L.get("db_notes", "Notes / Заметки / Нотатки") + ":", 
                    font=("Segoe UI", 13), text_color=colors["label_text"], anchor="nw").pack(anchor="nw")
        notes_text = ctk.CTkTextbox(notes_frame, height=80, font=("Segoe UI", 12),
                                   fg_color=colors["entry_bg"], text_color=colors["fg"], corner_radius=radius)
        notes_text.pack(fill="x", pady=(5, 0))
        notes_text.insert("1.0", rec.get("notes", ""))

        btn_row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        btn_row.pack(pady=20)

        def do_save_edit() -> None:
            from storage.database import PasswordDB
            new_label = lbl_var.get().strip() or L.get("db_no_label", "No label")
            new_pwd = pwd_var.get().strip() or None
            
            try:
                PasswordDB.update(
                    rec["id"], new_label, new_pwd, notes_text.get("1.0", "end-1c").strip(),
                    url_var.get().strip(), user_var.get().strip(), email_var.get().strip(),
                    cat_var.get().strip(), 1 if fav_var.get() else 0
                )
                dlg.destroy()
                self._refresh_db_window()
            except sqlite3.Error:
                pass

        ctk.CTkButton(btn_row, text=L.get("save", "Save / Сохранить / Зберегти"), width=110, height=34,
                     fg_color="#2d6a4f", corner_radius=radius, command=do_save_edit).pack(side="left", padx=8)
        ctk.CTkButton(btn_row, text=L.get("cancel", "Cancel / Отмена / Скасувати"), width=110, height=34,
                     fg_color="#8b0000", corner_radius=radius, command=dlg.destroy).pack(side="left", padx=8)

    def _close_db_window(self) -> None:
        """Close password database window"""
        if self.db_window and self.db_window.winfo_exists():
            try:
                self.db_window.grab_release()
                self.db_window.destroy()
            except tk.TclError:
                pass
            finally:
                self.db_window = None

    def _show_cloud_sync_dialog(self) -> None:
        """Show cloud sync dialog / Диалог облачной синхронизации / Діалог хмарної синхронізації"""
        import tkinter as tk
        import customtkinter as ctk
        from gui.dialogs import CTkMessageBox, safe_winfo_exists
        from utils.helpers import center_window_relative

        L = self._get_lang_strings() if hasattr(self, '_get_lang_strings') else {}
        lang = getattr(self, 'current_lang', 'RU')

        labels = {
            "RU": {
                "title":    "☁ Облачная синхронизация",
                "note":     "🔒 Синхронизируется только зашифрованный файл — ключ остаётся на устройстве",
                "url":      "🔗 URL WebDAV сервера:",
                "user":     "👤 Логин:",
                "pwd":      "🔑 Пароль:",
                "url_ph":   "https://cloud.example.com/remote.php/dav/files/user/",
                "test":     "Проверить соединение",
                "sync_up":  "⬆ Загрузить в облако",
                "sync_dn":  "⬇ Скачать из облака",
                "cancel":   "Закрыть",
                "testing":  "⏳ Проверка...",
                "ok":       "✅ Соединение успешно!",
                "fail":     "❌ Ошибка соединения",
                "no_cfg":   "Укажите URL, логин и пароль.",
                "uploading":"⏳ Загрузка...",
                "uploaded": "✅ База загружена в облако!",
                "downloading":"⏳ Скачивание...",
                "downloaded":"✅ База скачана из облака! Перезапустите приложение.",
                "no_lib":   "Библиотека requests не установлена.\npip install requests",
                "err":      "Ошибка",
            },
            "UA": {
                "title":    "☁ Хмарна синхронізація",
                "note":     "🔒 Синхронізується лише зашифрований файл — ключ залишається на пристрої",
                "url":      "🔗 URL WebDAV сервера:",
                "user":     "👤 Логін:",
                "pwd":      "🔑 Пароль:",
                "url_ph":   "https://cloud.example.com/remote.php/dav/files/user/",
                "test":     "Перевірити з'єднання",
                "sync_up":  "⬆ Завантажити в хмару",
                "sync_dn":  "⬇ Завантажити з хмари",
                "cancel":   "Закрити",
                "testing":  "⏳ Перевірка...",
                "ok":       "✅ З'єднання успішне!",
                "fail":     "❌ Помилка з'єднання",
                "no_cfg":   "Вкажіть URL, логін і пароль.",
                "uploading":"⏳ Завантаження...",
                "uploaded": "✅ Базу завантажено в хмару!",
                "downloading":"⏳ Завантаження...",
                "downloaded":"✅ Базу завантажено з хмари! Перезапустіть додаток.",
                "no_lib":   "Бібліотека requests не встановлена.\npip install requests",
                "err":      "Помилка",
            },
            "EN": {
                "title":    "☁ Cloud Sync",
                "note":     "🔒 Only the encrypted file is synced — your key never leaves the device",
                "url":      "🔗 WebDAV Server URL:",
                "user":     "👤 Username:",
                "pwd":      "🔑 Password:",
                "url_ph":   "https://cloud.example.com/remote.php/dav/files/user/",
                "test":     "Test Connection",
                "sync_up":  "⬆ Upload to Cloud",
                "sync_dn":  "⬇ Download from Cloud",
                "cancel":   "Close",
                "testing":  "⏳ Testing...",
                "ok":       "✅ Connection successful!",
                "fail":     "❌ Connection failed",
                "no_cfg":   "Please fill in URL, username and password.",
                "uploading":"⏳ Uploading...",
                "uploaded": "✅ Database uploaded to cloud!",
                "downloading":"⏳ Downloading...",
                "downloaded":"✅ Database downloaded! Please restart the app.",
                "no_lib":   "requests library is not installed.\npip install requests",
                "err":      "Error",
            },
        }
        T = labels.get(lang, labels["RU"])

        # Try to load saved config
        saved_url, saved_user, saved_pwd = "", "", ""
        try:
            from utils.cloud_sync import load_sync_config
            cfg = load_sync_config() or {}
            saved_url  = cfg.get("url", "")
            saved_user = cfg.get("username", "")
            saved_pwd  = cfg.get("password", "")
        except (ImportError, OSError, ValueError, KeyError):
            pass

        win = ctk.CTkToplevel(self.db_window if hasattr(self, 'db_window') and self.db_window else self)
        win.title(T["title"])
        win.resizable(False, False)
        win.grab_set()
        win.lift()
        win.focus_force()

        w, h = 680, 400
        parent_win = self.db_window if hasattr(self, 'db_window') and self.db_window else self
        center_window_relative(parent_win, win, w, h)

        pad = {"padx": 20, "pady": 6}

        # Note
        ctk.CTkLabel(win, text=T["note"], font=("Segoe UI", 11),
                     text_color="gray", wraplength=480, justify="left").pack(anchor="w", padx=20, pady=(15, 4))

        # URL
        ctk.CTkLabel(win, text=T["url"], font=("Segoe UI", 12, "bold"), anchor="w").pack(anchor="w", **pad)
        url_var = tk.StringVar(value=saved_url)
        ctk.CTkEntry(win, textvariable=url_var, height=34, font=("Segoe UI", 12),
                     placeholder_text=T["url_ph"], width=640).pack(padx=20)

        # Username
        ctk.CTkLabel(win, text=T["user"], font=("Segoe UI", 12, "bold"), anchor="w").pack(anchor="w", **pad)
        user_var = tk.StringVar(value=saved_user)
        ctk.CTkEntry(win, textvariable=user_var, height=34, font=("Segoe UI", 12), width=640).pack(padx=20)

        # Password
        ctk.CTkLabel(win, text=T["pwd"], font=("Segoe UI", 12, "bold"), anchor="w").pack(anchor="w", **pad)
        pwd_var = tk.StringVar(value=saved_pwd)
        ctk.CTkEntry(win, textvariable=pwd_var, height=34, show="*", font=("Segoe UI", 12), width=640).pack(padx=20)

        # Status label
        status_lbl = ctk.CTkLabel(win, text="", font=("Segoe UI", 12))
        status_lbl.pack(pady=(8, 0))

        def _get_cfg():
            return {
                "url":      url_var.get().strip(),
                "username": user_var.get().strip(),
                "password": pwd_var.get(),
            }

        def _save_and_get_sync():
            cfg = _get_cfg()
            if not cfg["url"] or not cfg["username"]:
                status_lbl.configure(text=T["no_cfg"], text_color="orange")
                return None
            try:
                from utils.cloud_sync import save_sync_config, create_sync_from_config
                save_sync_config(cfg)
                return create_sync_from_config(cfg)
            except ImportError:
                status_lbl.configure(text=T["no_lib"], text_color="#e04040")
                return None
            except (OSError, ValueError, RuntimeError, AttributeError) as e:
                status_lbl.configure(text=f"❌ {e}", text_color="#e04040")
                return None

        def do_test():
            status_lbl.configure(text=T["testing"], text_color="gray")
            win.update()
            sync = _save_and_get_sync()
            if not sync:
                return
            try:
                ok, msg = sync.test_connection()
                status_lbl.configure(
                    text=T["ok"] if ok else f"{T['fail']}: {msg}",
                    text_color="#40b040" if ok else "#e04040")
            except (OSError, ValueError, RuntimeError, AttributeError, ConnectionError) as e:
                status_lbl.configure(text=f"❌ {e}", text_color="#e04040")

        def do_upload():
            status_lbl.configure(text=T["uploading"], text_color="gray")
            win.update()
            sync = _save_and_get_sync()
            if not sync:
                return
            try:
                from storage.database import PasswordDB
                db_path = PasswordDB.get_db_path() if hasattr(PasswordDB, 'get_db_path') else None
                if not db_path:
                    import os
                    db_path = os.path.join(os.path.dirname(os.path.dirname(
                        os.path.abspath(__file__))), "data", "passwords.db")
                ok, msg = sync.upload(db_path)
                status_lbl.configure(
                    text=T["uploaded"] if ok else f"❌ {msg}",
                    text_color="#40b040" if ok else "#e04040")
            except (OSError, ValueError, RuntimeError, AttributeError, ConnectionError) as e:
                status_lbl.configure(text=f"❌ {e}", text_color="#e04040")

        def do_download():
            status_lbl.configure(text=T["downloading"], text_color="gray")
            win.update()
            sync = _save_and_get_sync()
            if not sync:
                return
            try:
                from storage.database import PasswordDB
                db_path = PasswordDB.get_db_path() if hasattr(PasswordDB, 'get_db_path') else None
                if not db_path:
                    import os
                    db_path = os.path.join(os.path.dirname(os.path.dirname(
                        os.path.abspath(__file__))), "data", "passwords.db")
                ok, msg = sync.download(db_path)
                status_lbl.configure(
                    text=T["downloaded"] if ok else f"❌ {msg}",
                    text_color="#40b040" if ok else "#e04040")
            except (OSError, ValueError, RuntimeError, AttributeError, ConnectionError) as e:
                status_lbl.configure(text=f"❌ {e}", text_color="#e04040")

        # Buttons
        btn_row = ctk.CTkFrame(win, fg_color="transparent")
        btn_row.pack(pady=(10, 15))

        ctk.CTkButton(btn_row, text=T["test"], command=do_test,
                      width=150, height=36, fg_color="#1565C0", hover_color="#1976D2",
                      font=("Segoe UI", 12, "bold")).pack(side="left", padx=5)

        ctk.CTkButton(btn_row, text=T["sync_up"], command=do_upload,
                      width=150, height=36, fg_color="#2d6a4f", hover_color="#3a8a65",
                      font=("Segoe UI", 12, "bold")).pack(side="left", padx=5)

        ctk.CTkButton(btn_row, text=T["sync_dn"], command=do_download,
                      width=160, height=36, fg_color="#6a3a2d", hover_color="#8a4a3a",
                      font=("Segoe UI", 12, "bold")).pack(side="left", padx=5)

        ctk.CTkButton(btn_row, text=T["cancel"], command=win.destroy,
                      width=100, height=36, fg_color="#444", hover_color="#555",
                      font=("Segoe UI", 12)).pack(side="left", padx=5)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
