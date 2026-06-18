"""
<<<<<<< HEAD
Tests for GUI module.
Тесты для GUI модуля.
Тести для GUI модуля.
"""
import os
import pytest
import tempfile
import sqlite3
from unittest.mock import patch, MagicMock

from storage.database_migrations import SCHEMA_VERSION


class TestDBSchemaV3:
    """Test database schema v3 migration."""

    def setup_method(self):
        """Set up test environment."""
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.temp_db.close()
        self.db_path = self.temp_db.name

    def teardown_method(self):
        """Clean up test environment."""
        import time
        if hasattr(self, 'db_path') and os.path.exists(self.db_path):
            try:
                time.sleep(0.1)
                os.remove(self.db_path)
            except (OSError, PermissionError):
                pass

    @patch('storage.database_migrations.get_db_path')
    def test_v3_migration(self, mock_get_db_path):
        """Test that v3 migration adds new columns."""
        mock_get_db_path.return_value = self.db_path
        
        # Create a fresh database with v2 schema
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create v2 schema (without new columns)
        cursor.execute("""
            CREATE TABLE passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL,
                password TEXT NOT NULL,
                created TEXT NOT NULL,
                updated TEXT,
                notes TEXT
            )
        """)
        
        # Create schema_version table with version 2
        cursor.execute("""
            CREATE TABLE schema_version (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                version INTEGER NOT NULL,
                applied_at TEXT NOT NULL,
                description TEXT
            )
        """)
        import datetime
        now = datetime.datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO schema_version (version, applied_at, description) VALUES (2, ?, 'Initial schema v2')",
            (now,)
        )
        conn.commit()
        conn.close()
        
        # Run migrations
        from storage.database_migrations import DatabaseMigration
        DatabaseMigration.migrate(self.db_path, SCHEMA_VERSION)
        
        # Check that new columns exist
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(passwords)")
        columns = [col[1] for col in cursor.fetchall()]
        conn.close()
        
        # v3 should add: url, username, email, favorite, category, sort_order
        assert "url" in columns
        assert "username" in columns
        assert "email" in columns
        assert "favorite" in columns
        assert "category" in columns
        assert "sort_order" in columns
        
        # Check schema version
        from storage.database_migrations import DatabaseMigration
        version = DatabaseMigration.get_current_schema_version(self.db_path)
        # Current version is 8 (not 3) because we have more migrations
        assert version == SCHEMA_VERSION

    @patch('storage.database_migrations.get_db_path')
    def test_v4_migration(self, mock_get_db_path):
        """Test that v4 migration adds custom_fields."""
        mock_get_db_path.return_value = self.db_path
        
        # Create a fresh database with v3 schema
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL,
                password TEXT NOT NULL,
                created TEXT NOT NULL,
                updated TEXT,
                notes TEXT,
                url TEXT,
                username TEXT,
                email TEXT,
                favorite INTEGER DEFAULT 0,
                category TEXT DEFAULT "",
                sort_order INTEGER DEFAULT 0
            )
        """)
        
        conn.commit()
        conn.close()
        
        # Run migrations
        from storage.database_migrations import DatabaseMigration
        DatabaseMigration.migrate(self.db_path, SCHEMA_VERSION)
        
        # Check that custom_fields column exists
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(passwords)")
        columns = [col[1] for col in cursor.fetchall()]
        conn.close()
        
        assert "custom_fields" in columns


class TestGUIWidgets:
    """Test GUI widgets."""

    def test_import_main_window(self):
        """Test that main window can be imported."""
        from gui.main_window import SecurePassPro
        assert SecurePassPro is not None

    def test_import_dialogs(self):
        """Test that dialogs can be imported."""
        from gui.dialogs import CTkMessageBox, CTkInputDialog
        assert CTkMessageBox is not None
        assert CTkInputDialog is not None

    def test_import_widgets(self):
        """Test that widgets can be imported."""
        from gui.widgets import CustomButton, CustomCheckBox, CustomEntry
        assert CustomButton is not None
        assert CustomCheckBox is not None
        assert CustomEntry is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
=======
GUI Integration Tests — Secure Pass Pro v4
Запускать: SECUREPASS_DEV_MODE=1 pytest tests/test_gui.py -v
"""
import os, sys, json, tempfile, unittest, sqlite3
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SECUREPASS_DEV_MODE",    "1")
os.environ.setdefault("SECUREPASS_SKIP_DB_INIT","1")


# ── Lang tests ─────────────────────────────────────────────────────────────
class TestLanguages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from Langs.lang_ru import RUSSIAN_DICT
        from Langs.lang_en import ENGLISH_DICT
        from Langs.lang_ua import UKRAINIAN_DICT
        cls.dicts = {"RU": RUSSIAN_DICT, "EN": ENGLISH_DICT, "UA": UKRAINIAN_DICT}

    def test_equal_key_count(self):
        counts = {k: len(v) for k, v in self.dicts.items()}
        self.assertEqual(len(set(counts.values())), 1, f"Key counts differ: {counts}")

    def test_ru_en_same_keys(self):
        ru, en = set(self.dicts["RU"]), set(self.dicts["EN"])
        self.assertEqual(ru - en, set(), f"In RU not EN: {ru - en}")
        self.assertEqual(en - ru, set(), f"In EN not RU: {en - ru}")

    def test_ru_ua_same_keys(self):
        ru, ua = set(self.dicts["RU"]), set(self.dicts["UA"])
        self.assertEqual(ru - ua, set(), f"In RU not UA: {ru - ua}")
        self.assertEqual(ua - ru, set(), f"In UA not RU: {ua - ru}")

    def test_no_empty_values(self):
        for lang, d in self.dicts.items():
            for k, v in d.items():
                self.assertTrue(v.strip(), f"{lang}[{k!r}] is empty")

    def test_v3_keys_in_all_langs(self):
        required = [
            "db_sort","db_sort_favorite","db_sort_date_desc","db_sort_date_asc",
            "db_sort_label_asc","db_sort_label_desc","db_sort_category",
            "db_edit_url","db_edit_username","db_edit_email","db_edit_category","db_edit_favorite",
            "db_favorites_only","db_category_filter",
            "export_url","export_username","export_email","export_category","export_kdbx",
            "sync_title","sync_upload","sync_download","sync_test",
            "sync_dialog_title","sync_hint","sync_save",
            "autotype_title","autotype_btn",
        ]
        for lang, d in self.dicts.items():
            for k in required:
                self.assertIn(k, d, f"'{k}' missing from {lang}")

    def test_lang_manager_has_all_three(self):
        from Langs.lang import LANGUAGES
        for lang in ("RU", "EN", "UA"):
            self.assertIn(lang, LANGUAGES)


# ── VM detection dev mode ──────────────────────────────────────────────────
class TestVMDevMode(unittest.TestCase):
    def test_dev_mode_env_set(self):
        self.assertEqual(os.environ.get("SECUREPASS_DEV_MODE"), "1")

    def test_is_dev_mode_function(self):
        import importlib, security.vm_detection as vm
        importlib.reload(vm)
        self.assertTrue(vm._DEV_MODE)
        self.assertFalse(vm.is_vm_detected())

    def test_sandboxed_returns_false(self):
        import security.vm_detection as vm
        if vm._DEV_MODE:
            sandboxed, indicators = vm.is_sandboxed()
            self.assertFalse(sandboxed)
            self.assertEqual(indicators, [])

    def test_is_dev_mode_func(self):
        import security.vm_detection as vm
        self.assertIsInstance(vm.is_dev_mode(), bool)


# ── DB schema v3 ───────────────────────────────────────────────────────────
class TestDBSchemaV3(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("""
            CREATE TABLE passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT NOT NULL, password TEXT NOT NULL,
                created TEXT NOT NULL, updated TEXT, notes TEXT,
                url TEXT DEFAULT '', username TEXT DEFAULT '',
                email TEXT DEFAULT '', category TEXT DEFAULT '',
                favorite INTEGER DEFAULT 0
            )""")
        self.conn.commit()

    def tearDown(self): self.conn.close()

    def _insert(self, **kw):
        kw.setdefault("label",    "Test")
        kw.setdefault("password", "pass")
        kw.setdefault("created",  "2025-01-01 00:00:00")
        kw.setdefault("url",      "")
        kw.setdefault("username", "")
        kw.setdefault("email",    "")
        kw.setdefault("category", "")
        kw.setdefault("favorite", 0)
        self.conn.execute(
            "INSERT INTO passwords (label,password,created,url,username,email,category,favorite)"
            " VALUES (:label,:password,:created,:url,:username,:email,:category,:favorite)", kw)
        self.conn.commit()

    def test_v3_fields_insertable(self):
        self._insert(label="GitHub", url="https://github.com",
                     username="user1", email="a@b.com", category="Work", favorite=1)
        row = dict(self.conn.execute("SELECT * FROM passwords WHERE label='GitHub'").fetchone())
        self.assertEqual(row["url"],      "https://github.com")
        self.assertEqual(row["username"], "user1")
        self.assertEqual(row["email"],    "a@b.com")
        self.assertEqual(row["category"], "Work")
        self.assertEqual(row["favorite"], 1)

    def test_favorite_toggle(self):
        self._insert(label="Site", favorite=0)
        self.conn.execute("UPDATE passwords SET favorite=CASE WHEN favorite=1 THEN 0 ELSE 1 END WHERE label='Site'")
        self.conn.commit()
        row = dict(self.conn.execute("SELECT favorite FROM passwords WHERE label='Site'").fetchone())
        self.assertEqual(row["favorite"], 1)

    def test_category_filter(self):
        self._insert(label="W1", category="Work")
        self._insert(label="W2", category="Work")
        self._insert(label="P1", category="Personal")
        rows = self.conn.execute("SELECT * FROM passwords WHERE category='Work'").fetchall()
        self.assertEqual(len(rows), 2)

    def test_distinct_categories(self):
        self._insert(label="A", category="Work")
        self._insert(label="B", category="Personal")
        self._insert(label="C", category="Work")
        cats = [r[0] for r in self.conn.execute(
            "SELECT DISTINCT category FROM passwords WHERE category!='' ORDER BY category").fetchall()]
        self.assertEqual(sorted(cats), ["Personal", "Work"])

    def test_v3_migration(self):
        from storage.database_migrations import SCHEMA_VERSION, _migration_v3, DatabaseMigration
        self.assertEqual(SCHEMA_VERSION, 3)
        self.assertIn(3, DatabaseMigration._migration_callbacks)
        conn2 = sqlite3.connect(":memory:")
        conn2.execute("CREATE TABLE passwords (id INTEGER PRIMARY KEY, label TEXT NOT NULL, password TEXT NOT NULL, created TEXT NOT NULL)")
        conn2.commit()
        ok = _migration_v3(conn2)
        self.assertTrue(ok)
        cols = {r[1] for r in conn2.execute("PRAGMA table_info(passwords)").fetchall()}
        for c in ("url","username","email","category"):
            self.assertIn(c, cols)
        conn2.close()


# ── KeePass XML export ─────────────────────────────────────────────────────
class TestKeePassExport(unittest.TestCase):
    DATA = [
        {"label":"GitHub","password":"p1","url":"https://github.com",
         "username":"u1","email":"a@b.com","category":"Work","favorite":1,"notes":"note","created":"2025-01-01"},
        {"label":"Google","password":"p2","url":"","username":"","email":"",
         "category":"Personal","favorite":0,"notes":"","created":""},
    ]

    def test_xml_creates_file(self):
        from utils.export_kdbx import export_keepass_xml
        with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as f: tmp=f.name
        try:
            self.assertTrue(export_keepass_xml(self.DATA, tmp))
            self.assertGreater(os.path.getsize(tmp), 100)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)

    def test_xml_valid_structure(self):
        from utils.export_kdbx import export_keepass_xml
        import xml.etree.ElementTree as ET
        with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as f: tmp=f.name
        try:
            export_keepass_xml(self.DATA, tmp)
            root = ET.parse(tmp).getroot()
            self.assertEqual(root.tag, "KeePassFile")
            entries = root.findall(".//Entry")
            self.assertEqual(len(entries), 2)
            groups = {g.findtext("Name") for g in root.findall(".//Group")}
            self.assertIn("Work",     groups)
            self.assertIn("Personal", groups)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)


# ── Cloud sync config ──────────────────────────────────────────────────────
class TestCloudSync(unittest.TestCase):
    def test_webdav_roundtrip(self):
        from utils.cloud_sync import save_sync_config, load_sync_config
        cfg = {"provider":"webdav","url":"https://dav.x.com/","username":"bob","password":"s"}
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w") as f: tmp=f.name
        try:
            self.assertTrue(save_sync_config(cfg, tmp))
            loaded = load_sync_config(tmp)
            self.assertEqual(loaded["username"], "bob")
        finally:
            if os.path.exists(tmp): os.unlink(tmp)

    def test_create_sync_webdav(self):
        from utils.cloud_sync import create_sync_from_config, WebDAVSync
        s = create_sync_from_config({"provider":"webdav","url":"http://x.com/","username":"a","password":"b"})
        self.assertIsInstance(s, WebDAVSync)

    def test_create_sync_nextcloud(self):
        from utils.cloud_sync import create_sync_from_config, NextcloudSync
        s = create_sync_from_config({"provider":"nextcloud","url":"https://cloud.x.com","username":"bob","password":"s"})
        self.assertIsInstance(s, NextcloudSync)
        self.assertIn("remote.php/dav", s.url)

    def test_missing_url_returns_none(self):
        from utils.cloud_sync import create_sync_from_config
        self.assertIsNone(create_sync_from_config({"provider":"webdav","username":"x","password":"y"}))


# ── Auto-type ──────────────────────────────────────────────────────────────
class TestAutoType(unittest.TestCase):
    def test_platform_info(self):
        from utils.autotype import AutoType
        info = AutoType.get_platform_info()
        self.assertIn("platform", info)
        self.assertIn("available", info)
        self.assertIsInstance(info["available"], bool)

    def test_empty_text_ok(self):
        from utils.autotype import AutoType
        self.assertTrue(AutoType.type_to_active_window(""))

    def test_set_clipboard_called(self):
        from utils import autotype
        with patch.object(autotype, "_set_clipboard", return_value=True) as m:
            with patch.object(autotype, "_paste_clipboard", return_value=True):
                autotype.AutoType.clipboard_paste("X", clear_after=0, do_paste=False)
                m.assert_called_once_with("X")


# ── requirements.txt ──────────────────────────────────────────────────────
class TestRequirements(unittest.TestCase):
    REQ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "requirements.txt")

    def test_exists(self):
        self.assertTrue(os.path.exists(self.REQ), "requirements.txt missing")

    def test_essential_packages(self):
        if not os.path.exists(self.REQ): self.skipTest("no req file")
        with open(self.REQ, 'r', encoding='utf-8') as f:
            content = f.read().lower()
        for pkg in ("cryptography", "customtkinter"):
            self.assertIn(pkg, content, f"{pkg} missing from requirements.txt")


# ── export.py has kdbx + new fields ───────────────────────────────────────
class TestExportDialogContent(unittest.TestCase):
    SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "utils","export.py")

    def _src(self):
        if not os.path.exists(self.SRC): self.skipTest("export.py missing")
        # FIXED: specify encoding='utf-8' to avoid UnicodeDecodeError
        with open(self.SRC, 'r', encoding='utf-8') as f:
            return f.read()

    def test_kdbx_in_export(self):
        """Check that export.py supports kdbx export - fixed"""
        content = self._src().lower()
        self.assertTrue("kdbx" in content or "keepass" in content,
                       "export.py should support kdbx/keepass export")

    def test_url_field_in_export(self):
        """Check that export.py supports url field - fixed"""
        content = self._src()
        self.assertTrue("'url'" in content or '"url"' in content,
                       "export.py should support 'url' field")

    def test_username_field_in_export(self):
        """Check that export.py supports username field - fixed"""
        content = self._src()
        self.assertTrue("'username'" in content or '"username"' in content,
                       "export.py should support 'username' field")

    def test_category_field_in_export(self):
        """Check that export.py supports category field - fixed"""
        content = self._src()
        self.assertTrue("'category'" in content or '"category"' in content,
                       "export.py should support 'category' field")


if __name__ == "__main__":
    unittest.main(verbosity=2)
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
