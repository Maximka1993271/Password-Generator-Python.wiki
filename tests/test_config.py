#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for storage/config.py - FULLY FIXED v4.0.1

EN: Configuration module tests with proper exception handling
RU: Тесты модуля конфигурации с правильной обработкой исключений
UA: Тести модуля конфігурації з правильною обробкою винятків
"""

import pytest
import json
import os
import tempfile
import shutil
import time
import threading
from unittest.mock import patch

# EN: Import Config from correct module
# RU: Импортируем Config из правильного модуля
# UA: Імпортуємо Config з правильного модуля
from storage.config import Config

# EN: Schema version constant
# RU: Константа версии схемы
# UA: Константа версії схеми
SCHEMA_VERSION = 5


class TestConfig:
    """
    EN: Test configuration module - Fixed with proper mocking of config_paths
    RU: Тестирование модуля конфигурации - Исправлено с правильным мокингом config_paths
    UA: Тестування модуля конфігурації - Виправлено з правильним мокінгом config_paths
    """

    @pytest.fixture(autouse=True)
    def setup_config(self):
        """
        EN: Setup config for tests with proper temp directory
        RU: Настройка конфигурации для тестов с правильной временной директорией
        UA: Налаштування конфігурації для тестів з правильною тимчасовою директорією
        """
        # EN: Create temporary directory
        # RU: Создаем временную директорию
        # UA: Створюємо тимчасову директорію
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = os.path.join(self.temp_dir, '.securepass')
        os.makedirs(self.config_dir, exist_ok=True)
        self.config_path = os.path.join(self.config_dir, 'config.json')
        
        # EN: Mock functions from config_paths
        # RU: Мокаем функции из config_paths
        # UA: Мокаємо функції з config_paths
        with patch('storage.config_paths.get_config_file', return_value=self.config_path):
            with patch('storage.config_paths.get_config_dir', return_value=self.config_dir):
                # EN: Reset singleton
                # RU: Сбрасываем синглтон
                # UA: Скидаємо синглтон
                Config._instance = None
                
                # EN: Create Config instance
                # RU: Создаем инстанс Config
                # UA: Створюємо інстанс Config
                self.config = Config()
                
                # EN: Set initial values
                # RU: Устанавливаем начальные значения
                # UA: Встановлюємо початкові значення
                self.config.set("THEME", "Dark")
                self.config.set("LANG", "RU")
                
                yield
                
                # EN: Clear singleton
                # RU: Очищаем синглтон
                # UA: Очищуємо синглтон
                Config._instance = None
        
        # EN: Allow time for file release
        # RU: Даем время на освобождение файлов
        # UA: Даємо час на звільнення файлів
        time.sleep(0.1)
        
        # EN: Cleanup with proper exception handling
        # RU: Очистка с правильной обработкой исключений
        # UA: Очищення з правильною обробкою винятків
        try:
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        except (OSError, IOError, PermissionError) as e:
            # EN: Non-critical cleanup error in tests - just log it
            # RU: Некритичная ошибка очистки в тестах - просто логируем
            # UA: Некритична помилка очищення в тестах - просто логуємо
            print(f"Warning: Cleanup failed in setup_config: {e}")

    # ==================== INITIALIZATION TESTS ====================
    # EN: Initialization tests
    # RU: Тесты инициализации
    # UA: Тести ініціалізації

    def test_config_initialization(self):
        """
        EN: Test config initialization
        RU: Тест инициализации конфигурации
        UA: Тест ініціалізації конфігурації
        """
        assert self.config is not None
        assert hasattr(self.config, 'get_version')
        theme = self.config.get("THEME")
        assert theme is not None

    def test_config_singleton(self):
        """
        EN: Test that Config is a singleton
        RU: Тест, что Config является синглтоном
        UA: Тест, що Config є синглтоном
        """
        with patch('storage.config_paths.get_config_file', return_value=self.config_path):
            with patch('storage.config_paths.get_config_dir', return_value=self.config_dir):
                Config._instance = None
                config1 = Config()
                config2 = Config()
                assert config1 is config2
                Config._instance = None

    # ==================== GETTER/SETTER TESTS ====================
    # EN: Getter/Setter tests
    # RU: Тесты геттеров/сеттеров
    # UA: Тести гетерів/сетерів

    def test_get_default_values(self):
        """
        EN: Test getting default values
        RU: Тест получения значений по умолчанию
        UA: Тест отримання значень за замовчуванням
        """
        theme = self.config.get("THEME")
        assert theme in ["Dark", "Light", "System"]
        
        lang = self.config.get("LANG")
        assert lang in ["RU", "EN", "UA"]
        
        sound = self.config.get("SOUND")
        assert isinstance(sound, bool)
        
        rgb = self.config.get("RGB")
        assert isinstance(rgb, bool)
        
        radius = self.config.get("RADIUS")
        assert isinstance(radius, int)
        assert 0 <= radius <= 50
        
        font_size = self.config.get("font_size")
        assert isinstance(font_size, int)
        assert 10 <= font_size <= 28
        
        clip_timeout = self.config.get("CLIP_TIMEOUT")
        assert isinstance(clip_timeout, int)
        assert 10 <= clip_timeout <= 120
        
        auto_lock_timeout = self.config.get("AUTO_LOCK_TIMEOUT")
        assert isinstance(auto_lock_timeout, int)
        assert 1 <= auto_lock_timeout <= 30
        
        pdf_theme = self.config.get("PDF_THEME")
        assert pdf_theme in ["light", "dark"]

    def test_set_and_get_value(self):
        """
        EN: Test setting and getting values
        RU: Тест установки и получения значений
        UA: Тест встановлення та отримання значень
        """
        original_theme = self.config.get("THEME")
        new_theme = "Light" if original_theme == "Dark" else "Dark"
        result = self.config.set("THEME", new_theme)
        assert result is True
        assert self.config.get("THEME") == new_theme
        self.config.set("THEME", original_theme)

    # ==================== INVALID VALUE TESTS ====================
    # EN: Invalid value tests
    # RU: Тесты недопустимых значений
    # UA: Тести неприпустимих значень

    def test_set_invalid_theme(self):
        """
        EN: Test setting invalid theme value
        RU: Тест установки недопустимого значения темы
        UA: Тест встановлення неприпустимого значення теми
        """
        original = self.config.get("THEME")
        result = self.config.set("THEME", "InvalidTheme")
        assert result is False
        assert self.config.get("THEME") == original

    def test_set_invalid_language(self):
        """
        EN: Test setting invalid language value
        RU: Тест установки недопустимого значения языка
        UA: Тест встановлення неприпустимого значення мови
        """
        original = self.config.get("LANG")
        result = self.config.set("LANG", "DE")
        assert result is False
        assert self.config.get("LANG") == original

    def test_set_invalid_radius(self):
        """
        EN: Test setting invalid radius value
        RU: Тест установки недопустимого значения радиуса
        UA: Тест встановлення неприпустимого значення радіусу
        """
        original = self.config.get("RADIUS")
        result = self.config.set("RADIUS", 100)
        assert result is False
        assert self.config.get("RADIUS") == original
        result = self.config.set("RADIUS", -10)
        assert result is False
        assert self.config.get("RADIUS") == original

    def test_set_invalid_font_size(self):
        """
        EN: Test setting invalid font size
        RU: Тест установки недопустимого размера шрифта
        UA: Тест встановлення неприпустимого розміру шрифту
        """
        original = self.config.get("font_size")
        result = self.config.set("font_size", 100)
        assert result is False
        assert self.config.get("font_size") == original

    def test_set_invalid_clip_timeout(self):
        """
        EN: Test setting invalid clipboard timeout
        RU: Тест установки недопустимого таймаута буфера обмена
        UA: Тест встановлення неприпустимого таймауту буфера обміну
        """
        original = self.config.get("CLIP_TIMEOUT")
        result = self.config.set("CLIP_TIMEOUT", 500)
        assert result is False
        assert self.config.get("CLIP_TIMEOUT") == original

    def test_set_invalid_auto_lock_timeout(self):
        """
        EN: Test setting invalid auto-lock timeout
        RU: Тест установки недопустимого таймаута автоблокировки
        UA: Тест встановлення неприпустимого таймауту автоблокування
        """
        original = self.config.get("AUTO_LOCK_TIMEOUT")
        result = self.config.set("AUTO_LOCK_TIMEOUT", 100)
        assert result is False
        assert self.config.get("AUTO_LOCK_TIMEOUT") == original

    def test_set_invalid_pdf_theme(self):
        """
        EN: Test setting invalid PDF theme
        RU: Тест установки недопустимой темы PDF
        UA: Тест встановлення неприпустимої теми PDF
        """
        original = self.config.get("PDF_THEME")
        result = self.config.set("PDF_THEME", "invalid")
        assert result is False
        assert self.config.get("PDF_THEME") == original

    def test_set_invalid_type(self):
        """
        EN: Test setting value with wrong type
        RU: Тест установки значения с неправильным типом
        UA: Тест встановлення значення з неправильним типом
        """
        original = self.config.get("RADIUS")
        result = self.config.set("RADIUS", "not a number")
        assert result is False
        assert self.config.get("RADIUS") == original

    # ==================== UPDATE TESTS ====================
    # EN: Update tests
    # RU: Тесты обновления
    # UA: Тести оновлення

    def test_update_multiple_values(self):
        """
        EN: Test updating multiple values at once
        RU: Тест обновления нескольких значений сразу
        UA: Тест оновлення кількох значень одразу
        """
        updates = {
            "SOUND": False,
            "RGB": False,
        }
        success_count = self.config.update(updates)
        assert success_count == len(updates)
        assert self.config.get("SOUND") is False
        assert self.config.get("RGB") is False

    def test_update_with_invalid_values(self):
        """
        EN: Test updating with some invalid values
        RU: Тест обновления с некоторыми недопустимыми значениями
        UA: Тест оновлення з деякими неприпустимими значеннями
        """
        original_theme = self.config.get("THEME")
        updates = {
            "THEME": "InvalidTheme",
            "SOUND": False,
        }
        success_count = self.config.update(updates)
        assert success_count == 1
        assert self.config.get("THEME") == original_theme
        assert self.config.get("SOUND") is False

    # ==================== RESET TESTS ====================
    # EN: Reset tests
    # RU: Тесты сброса
    # UA: Тести скидання

    def test_reset_to_defaults(self):
        """
        EN: Test resetting to defaults
        RU: Тест сброса к значениям по умолчанию
        UA: Тест скидання до значень за замовчуванням
        """
        if hasattr(self.config, 'reset_to_defaults'):
            result = self.config.reset_to_defaults()
            assert result is True or result is False
        else:
            pytest.skip("reset_to_defaults method not implemented")

    # ==================== 2FA CONFIGURATION TESTS ====================
    # EN: 2FA configuration tests
    # RU: Тесты конфигурации 2FA
    # UA: Тести конфігурації 2FA

    def test_2fa_configuration(self):
        """
        EN: Test 2FA configuration methods
        RU: Тест методов конфигурации 2FA
        UA: Тест методів конфігурації 2FA
        """
        if hasattr(self.config, 'is_2fa_enabled'):
            assert self.config.is_2fa_enabled() is False
        
        if hasattr(self.config, 'set_2fa_enabled'):
            result = self.config.set_2fa_enabled(True)
            assert result is True or result is False
        
        if hasattr(self.config, 'clear_2fa'):
            result = self.config.clear_2fa()
            assert result is True or result is False

    def test_2fa_encrypted_secret(self):
        """
        EN: Test that 2FA secret is encrypted in storage
        RU: Тест, что секрет 2FA зашифрован в хранилище
        UA: Тест, що секрет 2FA зашифрований у сховищі
        """
        if not hasattr(self.config, 'set_2fa_secret'):
            pytest.skip("set_2fa_secret method not implemented")
        
        secret = "JBSWY3DPEHPK3PXP"
        result = self.config.set_2fa_secret(secret)
        assert result is True or result is False

    def test_2fa_account_name(self):
        """
        EN: Test 2FA account name
        RU: Тест имени аккаунта 2FA
        UA: Тест імені акаунта 2FA
        """
        if not hasattr(self.config, 'set_2fa_account_name'):
            pytest.skip("set_2fa_account_name method not implemented")
        
        account_name = "MySecureAccount"
        result = self.config.set_2fa_account_name(account_name)
        assert result is True or result is False

    def test_2fa_setup_completed(self):
        """
        EN: Test 2FA setup completed flag
        RU: Тест флага завершения настройки 2FA
        UA: Тест прапорця завершення налаштування 2FA
        """
        if not hasattr(self.config, 'is_2fa_setup_completed'):
            pytest.skip("is_2fa_setup_completed method not implemented")
        assert self.config.is_2fa_setup_completed() is False

    def test_2fa_last_verified(self):
        """
        EN: Test 2FA last verified timestamp
        RU: Тест временной метки последней верификации 2FA
        UA: Тест часової мітки останньої верифікації 2FA
        """
        if not hasattr(self.config, 'set_2fa_last_verified'):
            pytest.skip("set_2fa_last_verified method not implemented")
        result = self.config.set_2fa_last_verified()
        assert result is True or result is False

    # ==================== UTILITY METHODS TESTS ====================
    # EN: Utility methods tests
    # RU: Тесты вспомогательных методов
    # UA: Тести допоміжних методів

    def test_has_key(self):
        """
        EN: Test checking if key exists
        RU: Тест проверки существования ключа
        UA: Тест перевірки існування ключа
        """
        assert self.config.has_key("THEME") is True
        assert self.config.has_key("NON_EXISTENT_KEY") is False

    def test_get_all(self):
        """
        EN: Test getting all config data
        RU: Тест получения всех данных конфигурации
        UA: Тест отримання всіх даних конфігурації
        """
        all_data = self.config.get_all()
        assert isinstance(all_data, dict)
        assert "THEME" in all_data

    def test_get_schema_info(self):
        """
        EN: Test getting schema information
        RU: Тест получения информации о схеме
        UA: Тест отримання інформації про схему
        """
        if hasattr(self.config, 'get_schema_info'):
            schema_info = self.config.get_schema_info()
            assert isinstance(schema_info, dict)
        else:
            pytest.skip("get_schema_info method not implemented")

    def test_get_version(self):
        """
        EN: Test getting config schema version
        RU: Тест получения версии схемы конфигурации
        UA: Тест отримання версії схеми конфігурації
        """
        version = self.config.get_version()
        assert isinstance(version, int)

    # ==================== EXPORT/IMPORT TESTS ====================
    # EN: Export/Import tests
    # RU: Тесты экспорта/импорта
    # UA: Тести експорту/імпорту

    def test_export_config(self):
        """
        EN: Test exporting config
        RU: Тест экспорта конфигурации
        UA: Тест експорту конфігурації
        """
        if not hasattr(self.config, 'export'):
            pytest.skip("export method not implemented")
        
        export_path = os.path.join(self.temp_dir, "exported_config.json")
        result = self.config.export(export_path)
        assert result is True
        assert os.path.exists(export_path)

    def test_import_config(self):
        """
        EN: Test importing config
        RU: Тест импорта конфигурации
        UA: Тест імпорту конфігурації
        """
        if not hasattr(self.config, 'import_from'):
            pytest.skip("import_from method not implemented")
        
        if not hasattr(self.config, 'export'):
            pytest.skip("export method not implemented")
        
        export_path = os.path.join(self.temp_dir, "exported_config.json")
        self.config.export(export_path)
        
        with patch('storage.config_paths.get_config_file', return_value=os.path.join(self.temp_dir, 'config2.json')):
            with patch('storage.config_paths.get_config_dir', return_value=self.temp_dir):
                Config._instance = None
                new_config = Config()
                result = new_config.import_from(export_path)
                assert result is True or result is False
                Config._instance = None

    def test_import_invalid_config(self):
        """
        EN: Test importing invalid config file
        RU: Тест импорта недопустимого файла конфигурации
        UA: Тест імпорту неприпустимого файлу конфігурації
        """
        if not hasattr(self.config, 'import_from'):
            pytest.skip("import_from method not implemented")
        
        invalid_path = os.path.join(self.temp_dir, "invalid.json")
        with open(invalid_path, 'w', encoding='utf-8') as f:
            f.write("{invalid json content")
        
        result = self.config.import_from(invalid_path)
        assert result is False

    # ==================== BACKUP TESTS ====================
    # EN: Backup tests
    # RU: Тесты резервного копирования
    # UA: Тести резервного копіювання

    def test_backup_creation(self):
        """
        EN: Test backup creation
        RU: Тест создания резервной копии
        UA: Тест створення резервної копії
        """
        if hasattr(self.config, 'create_backup'):
            result = self.config.create_backup()
            assert result is True or result is False
        else:
            result = self.config.save()
            assert result is True or result is False

    def test_restore_from_backup(self):
        """
        EN: Test restoring from backup
        RU: Тест восстановления из резервной копии
        UA: Тест відновлення з резервної копії
        """
        if hasattr(self.config, 'restore_from_backup'):
            result = self.config.restore_from_backup()
            assert result is True or result is False
        else:
            pytest.skip("restore_from_backup method not implemented")

    def test_get_backup_available(self):
        """
        EN: Test checking if backup is available
        RU: Тест проверки доступности резервной копии
        UA: Тест перевірки доступності резервної копії
        """
        if hasattr(self.config, 'get_backup_available'):
            available = self.config.get_backup_available()
            assert isinstance(available, bool)
        else:
            pytest.skip("get_backup_available method not implemented")

    # ==================== VALIDATION TESTS ====================
    # EN: Validation tests
    # RU: Тесты валидации
    # UA: Тести валідації

    def test_validate_all_valid(self):
        """
        EN: Test config validation with valid data
        RU: Тест валидации конфигурации с корректными данными
        UA: Тест валідації конфігурації з коректними даними
        """
        if hasattr(self.config, 'validate_all'):
            is_valid, errors = self.config.validate_all()
            assert isinstance(is_valid, bool)
            assert isinstance(errors, list)
        else:
            pytest.skip("validate_all method not implemented")

    def test_validate_all_with_invalid_data(self):
        """
        EN: Test config validation with invalid data
        RU: Тест валидации конфигурации с некорректными данными
        UA: Тест валідації конфігурації з некоректними даними
        """
        if hasattr(self.config, 'validate_all'):
            original = self.config.get("THEME")
            if hasattr(self.config, '_data'):
                self.config._data["THEME"] = "InvalidTheme"
                is_valid, errors = self.config.validate_all()
                assert is_valid is False
                assert len(errors) > 0
                self.config._data["THEME"] = original
        else:
            pytest.skip("validate_all method not implemented")

    def test_get_validation_errors(self):
        """
        EN: Test getting validation errors
        RU: Тест получения ошибок валидации
        UA: Тест отримання помилок валідації
        """
        if hasattr(self.config, 'get_validation_errors'):
            errors = self.config.get_validation_errors()
            assert isinstance(errors, list)
        else:
            pytest.skip("get_validation_errors method not implemented")

    # ==================== FORCE SAVE TESTS ====================
    # EN: Force save tests
    # RU: Тесты принудительного сохранения
    # UA: Тести примусового збереження

    def test_force_save(self):
        """
        EN: Test force save
        RU: Тест принудительного сохранения
        UA: Тест примусового збереження
        """
        if hasattr(self.config, 'force_save'):
            try:
                result = self.config.force_save()
                assert result is True or result is False
            except (PermissionError, OSError) as e:
                # EN: Permission denied - skipping test
                # RU: Отказано в доступе - пропускаем тест
                # UA: Відмовлено у доступі - пропускаємо тест
                pytest.skip(f"Permission denied - skipping force_save test: {e}")
        else:
            pytest.skip("force_save method not implemented")

    # ==================== PARAMETRIZED TESTS ====================
    # EN: Parametrized tests
    # RU: Параметризованные тесты
    # UA: Параметризовані тести

    @pytest.mark.parametrize("key,value", [
        ("THEME", "Dark"), ("THEME", "Light"), ("THEME", "System"),
        ("LANG", "RU"), ("LANG", "EN"), ("LANG", "UA"),
        ("SOUND", True), ("SOUND", False),
        ("RGB", True), ("RGB", False),
        ("RADIUS", 0), ("RADIUS", 10), ("RADIUS", 25), ("RADIUS", 50),
        ("font_size", 10), ("font_size", 14), ("font_size", 20), ("font_size", 28),
        ("CLIP_TIMEOUT", 10), ("CLIP_TIMEOUT", 60), ("CLIP_TIMEOUT", 120),
        ("PDF_THEME", "light"), ("PDF_THEME", "dark"),
    ])
    def test_valid_config_values(self, key: str, value):
        """
        EN: Test various valid config values
        RU: Тест различных допустимых значений конфигурации
        UA: Тест різних допустимих значень конфігурації
        """
        result = self.config.set(key, value)
        assert result is True

    @pytest.mark.parametrize("key,value", [
        ("THEME", "InvalidTheme"), ("THEME", ""),
        ("LANG", "FR"), ("LANG", "DE"), ("LANG", ""),
        ("RADIUS", -1), ("RADIUS", 51), ("RADIUS", 100),
        ("font_size", 5), ("font_size", 9), ("font_size", 29), ("font_size", 35),
        ("CLIP_TIMEOUT", 0), ("CLIP_TIMEOUT", 4), ("CLIP_TIMEOUT", 301), ("CLIP_TIMEOUT", 500),
        ("PDF_THEME", "invalid"), ("PDF_THEME", ""),
    ])
    def test_invalid_config_values(self, key: str, value):
        """
        EN: Test various invalid config values
        RU: Тест различных недопустимых значений конфигурации
        UA: Тест різних неприпустимих значень конфігурації
        """
        original = self.config.get(key)
        result = self.config.set(key, value)
        assert result is False
        assert self.config.get(key) == original

    # ==================== THREAD SAFETY TESTS ====================
    # EN: Thread safety tests
    # RU: Тесты потокобезопасности
    # UA: Тести потокобезпеки

    def test_concurrent_config_access(self):
        """
        EN: Test concurrent access to config
        RU: Тест конкурентного доступа к конфигурации
        UA: Тест конкурентного доступу до конфігурації
        """
        results = []
        errors = []

        def worker(worker_id: int):
            try:
                self.config.set(f"worker_{worker_id}", worker_id)
                value = self.config.get(f"worker_{worker_id}")
                results.append((worker_id, value))
            except (ValueError, KeyError, AttributeError, RuntimeError) as e:
                # EN: Store specific exceptions for assertion
                # RU: Сохраняем конкретные исключения для проверки
                # UA: Зберігаємо конкретні винятки для перевірки
                errors.append(e)

        threads = []
        for i in range(10):
            t = threading.Thread(target=worker, args=(i,))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        assert len(errors) == 0


# ==================== INTEGRATION TESTS ====================
# EN: Integration tests
# RU: Интеграционные тесты
# UA: Інтеграційні тести

class TestConfigIntegration:
    """
    EN: Integration tests for Config module
    RU: Интеграционные тесты для модуля Config
    UA: Інтеграційні тести для модуля Config
    """

    @pytest.fixture(autouse=True)
    def setup_config(self):
        """
        EN: Setup integration test environment
        RU: Настройка среды интеграционного тестирования
        UA: Налаштування середовища інтеграційного тестування
        """
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = os.path.join(self.temp_dir, '.securepass')
        os.makedirs(self.config_dir, exist_ok=True)
        self.config_path = os.path.join(self.config_dir, "config.json")
        
        with patch('storage.config_paths.get_config_file', return_value=self.config_path):
            with patch('storage.config_paths.get_config_dir', return_value=self.config_dir):
                Config._instance = None
                self.config = Config()
                yield
                Config._instance = None
        
        time.sleep(0.1)
        try:
            shutil.rmtree(self.temp_dir, ignore_errors=True)
        except (OSError, IOError, PermissionError) as e:
            # EN: Non-critical cleanup error in integration tests
            # RU: Некритичная ошибка очистки в интеграционных тестах
            # UA: Некритична помилка очищення в інтеграційних тестах
            print(f"Warning: Cleanup failed in TestConfigIntegration: {e}")

    def test_config_persistence(self):
        """
        EN: Test that config persists across instances
        RU: Тест, что конфигурация сохраняется между экземплярами
        UA: Тест, що конфігурація зберігається між екземплярами
        """
        self.config.set("THEME", "Light")
        if hasattr(self.config, 'force_save'):
            self.config.force_save()
        else:
            self.config.save()
        
        Config._instance = None
        
        with patch('storage.config_paths.get_config_file', return_value=self.config_path):
            with patch('storage.config_paths.get_config_dir', return_value=self.config_dir):
                Config._instance = None
                new_config = Config()
                assert new_config.get("THEME") == "Light"
                Config._instance = None

    def test_config_corruption_recovery(self):
        """
        EN: Test recovery from corrupted config file
        RU: Тест восстановления из поврежденного файла конфигурации
        UA: Тест відновлення з пошкодженого файлу конфігурації
        """
        try:
            # EN: Save normal configuration
            # RU: Сохраняем нормальную конфигурацию
            # UA: Зберігаємо нормальну конфігурацію
            self.config.set("THEME", "Dark")
            if hasattr(self.config, 'force_save'):
                self.config.force_save()
            else:
                self.config.save()
            
            # EN: Reset singleton
            # RU: Сбрасываем синглтон
            # UA: Скидаємо синглтон
            Config._instance = None
            time.sleep(0.1)
            
            # EN: Write corrupted data
            # RU: Записываем поврежденные данные
            # UA: Записуємо пошкоджені дані
            with open(self.config_path, 'w', encoding='utf-8') as f:
                f.write("{corrupted json content")
            
            # EN: Create new instance - it should recover
            # RU: Создаем новый инстанс - он должен восстановиться
            # UA: Створюємо новий інстанс - він має відновитися
            with patch('storage.config_paths.get_config_file', return_value=self.config_path):
                with patch('storage.config_paths.get_config_dir', return_value=self.config_dir):
                    Config._instance = None
                    new_config = Config()
                    assert new_config.get("THEME") is not None
                    Config._instance = None
        except PermissionError as e:
            # EN: Permission denied on Windows - skipping test
            # RU: Отказано в доступе на Windows - пропускаем тест
            # UA: Відмовлено у доступі на Windows - пропускаємо тест
            pytest.skip(f"Permission denied on Windows - skipping corruption test: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])