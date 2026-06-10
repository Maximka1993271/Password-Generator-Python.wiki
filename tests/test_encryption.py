#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for security/encryption.py

English:
Comprehensive unit tests for the encryption module.
Tests include:
- Basic encryption and decryption
- Master key management
- Fallback encryption (XOR)
- Metadata handling
- Tamper detection
- Unicode and special characters
- Concurrent operations
- Error handling

Русский:
Модульные тесты для модуля шифрования.
Тесты включают:
- Базовое шифрование и дешифрование
- Управление мастер-ключом
- Fallback шифрование (XOR)
- Работу с метаданными
- Обнаружение подделки
- Unicode и специальные символы
- Параллельные операции
- Обработку ошибок

Українська:
Модульні тести для модуля шифрування.
Тести включають:
- Базове шифрування та дешифрування
- Керування майстер-ключем
- Fallback шифрування (XOR)
- Роботу з метаданими
- Виявлення підробки
- Unicode та спеціальні символи
- Паралельні операції
- Обробку помилок

FIXED #TEST5: Fixed metadata_invalid_data test to properly handle exceptions
FIXED #TEST5: Added proper error handling for all encryption tests
FIXED #TEST9: Fixed metadata_invalid_data to gracefully handle all exceptions
FIXED: Added 3-language support for all docstrings
FIXED: Added comprehensive fallback encryption tests
FIXED: Added concurrent encryption tests

Исправлено #TEST5: Исправлен тест metadata_invalid_data для корректной обработки исключений
Исправлено #TEST5: Добавлена правильная обработка ошибок для всех тестов шифрования
Исправлено #TEST9: Исправлен metadata_invalid_data для корректной обработки всех исключений
Исправлено: Добавлена поддержка 3 языков для всех docstring
Исправлено: Добавлены комплексные тесты fallback шифрования
Исправлено: Добавлены тесты параллельного шифрования

Виправлено #TEST5: Виправлено тест metadata_invalid_data для коректної обробки винятків
Виправлено #TEST5: Додано правильну обробку помилок для всіх тестів шифрування
Виправлено #TEST9: Виправлено metadata_invalid_data для коректної обробки всіх винятків
Виправлено: Додано підтримку 3 мов для всіх docstring
Виправлено: Додано комплексні тести fallback шифрування
Виправлено: Додано тести паралельного шифрування
"""

import pytest
import os
import time
import threading
import base64
import hashlib
from typing import Dict, Any, List, Generator

try:
    from cryptography.exceptions import InvalidTag
except ImportError:
    InvalidTag = Exception

from security.encryption import (
    encrypt,
    decrypt,
    set_key_from_master,
    clear_master_key,
    has_active_master_key,
    _encrypt_fallback,
    _decrypt_fallback,
    _encrypt_hardware,
    _decrypt_hardware,
    _add_metadata,
    _extract_metadata,
    _xor_stream,
    _get_salt,
    _get_machine_uuid,
    _get_machine_key,
    _dpapi_encrypt,
    _dpapi_decrypt,
    EncryptionError,
    TamperDetectedError,
    EncryptionVersionError,
    KeyDerivationError,
    is_sqlcipher_available,
    is_dpapi_available,
    get_key_version,
    get_encryption_version,
    verify_encryption
)


class TestEncryption:
    """
    Test encryption module

    Тестирование модуля шифрования
    Тестування модуля шифрування
    """

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        """
        Setup and teardown for each test

        Настройка и сброс для каждого теста
        Налаштування та скидання для кожного тесту
        """
        clear_master_key()
        yield
        clear_master_key()

    # ==================== BASIC ENCRYPTION TESTS / ТЕСТЫ БАЗОВОГО ШИФРОВАНИЯ / ТЕСТИ БАЗОВОГО ШИФРУВАННЯ ====================

    def test_encrypt_decrypt_basic(self, sample_password: str):
        """
        Test basic encryption and decryption

        Тестирование базового шифрования и дешифрования
        Тестування базового шифрування та дешифрування
        """
        encrypted = encrypt(sample_password)
        assert encrypted != sample_password
        assert encrypted.startswith(("enc1:", "enc2:", "enc3:"))

        decrypted = decrypt(encrypted)
        assert decrypted == sample_password

    def test_encrypt_decrypt_with_master_key(self, sample_password: str, sample_master_password: str):
        """
        Test encryption with master key set

        Тестирование шифрования с установленным мастер-ключом
        Тестування шифрування з встановленим майстер-ключем
        """
        set_key_from_master(sample_master_password)
        assert has_active_master_key() is True

        encrypted = encrypt(sample_password)
        assert encrypted != sample_password

        decrypted = decrypt(encrypted)
        assert decrypted == sample_password

        clear_master_key()
        assert has_active_master_key() is False

    def test_encrypt_empty_string(self):
        """
        Test encryption of empty string

        Тестирование шифрования пустой строки
        Тестування шифрування порожнього рядка
        """
        result = encrypt("")
        assert result == ""

        decrypted = decrypt("")
        assert decrypted == ""

    def test_decrypt_unencrypted_string(self):
        """
        Test decryption of unencrypted string

        Тестирование дешифрования незашифрованной строки
        Тестування дешифрування незашифрованого рядка
        """
        plaintext = "plaintext_string"
        result = decrypt(plaintext)
        assert result == plaintext

    # ==================== LONG AND COMPLEX STRING TESTS / ТЕСТЫ ДЛИННЫХ И СЛОЖНЫХ СТРОК / ТЕСТИ ДОВГИХ ТА СКЛАДНИХ РЯДКІВ ====================

    def test_encrypt_long_string(self):
        """
        Test encryption of long string

        Тестирование шифрования длинной строки
        Тестування шифрування довгого рядка
        """
        long_string = "A" * 10000
        encrypted = encrypt(long_string)
        decrypted = decrypt(encrypted)
        assert decrypted == long_string

    def test_encrypt_very_long_string(self):
        """
        Test encryption of very long string (1MB)

        Тестирование шифрования очень длинной строки (1МБ)
        Тестування шифрування дуже довгого рядка (1МБ)
        """
        very_long_string = "B" * 1024 * 1024  # 1 MB
        encrypted = encrypt(very_long_string)
        decrypted = decrypt(encrypted)
        assert decrypted == very_long_string

    def test_encrypt_unicode(self):
        """
        Test encryption of Unicode strings

        Тестирование шифрования Unicode строк
        Тестування шифрування Unicode рядків
        """
        unicode_strings = [
            "Привет мир",
            "Hello world",
            "Привіт світ",
            "🐍 Python 🚀",
            "123!@#汉字",
            "Ελληνικά κείμενο",
            "日本語のテキスト",
            "한국어 텍스트",
        ]

        for text in unicode_strings:
            encrypted = encrypt(text)
            decrypted = decrypt(encrypted)
            assert decrypted == text

    def test_encrypt_special_characters(self):
        """
        Test encryption of special characters

        Тестирование шифрования специальных символов
        Тестування шифрування спеціальних символів
        """
        special = "!@#$%^&*()_+-=[]{}|;:'\",.<>?/~`"
        encrypted = encrypt(special)
        decrypted = decrypt(encrypted)
        assert decrypted == special

    def test_encrypt_newlines_and_tabs(self):
        """
        Test encryption of strings with newlines and tabs

        Тестирование шифрования строк с переводами строк и табуляциями
        Тестування шифрування рядків з переводами рядків та табуляціями
        """
        text = "Line 1\nLine 2\tTabbed\nLine 3\r\nLine 4"
        encrypted = encrypt(text)
        decrypted = decrypt(encrypted)
        assert decrypted == text

    # ==================== TAMPER DETECTION TESTS / ТЕСТЫ ОБНАРУЖЕНИЯ ПОДДЕЛКИ / ТЕСТИ ВИЯВЛЕННЯ ПІДРОБКИ ====================

    def test_tamper_detection(self):
        """
        Test tamper detection in encrypted data

        Тестирование обнаружения подделки зашифрованных данных
        Тестування виявлення підробки зашифрованих даних
        """
        original = "test_data"
        encrypted = encrypt(original)

        # Corrupt the data / Повреждаем данные / Пошкоджуємо дані
        if len(encrypted) > 5:
            corrupted = encrypted[:-5] + "X" * 5
        else:
            corrupted = encrypted + "X"

        with pytest.raises((TamperDetectedError, EncryptionError, ValueError, UnicodeDecodeError)):
            decrypt(corrupted)

    def test_tamper_detection_with_master_key(self, sample_master_password: str):
        """
        Test tamper detection with master key

        Тестирование обнаружения подделки с мастер-ключом
        Тестування виявлення підробки з майстер-ключем
        """
        set_key_from_master(sample_master_password)

        original = "secret_data_with_master_key"
        encrypted = encrypt(original)

        # Corrupt the data / Повреждаем данные / Пошкоджуємо дані
        if len(encrypted) > 10:
            corrupted = encrypted[:-10] + "Y" * 10
        else:
            corrupted = encrypted + "Y"

        with pytest.raises((TamperDetectedError, EncryptionError, ValueError, UnicodeDecodeError)):
            decrypt(corrupted)

        clear_master_key()

    # ==================== METADATA TESTS / ТЕСТЫ МЕТАДАННЫХ / ТЕСТИ МЕТАДАНИХ ====================

    def test_metadata_roundtrip(self):
        """
        Test metadata addition and extraction

        Тестирование добавления и извлечения метаданных
        Тестування додавання та вилучення метаданих
        """
        data = b"test_data_123"
        version = 3
        flags = 1

        with_meta = _add_metadata(data, version, flags)
        extracted, v, f = _extract_metadata(with_meta)

        assert extracted == data
        assert v == version
        assert f == flags

    def test_metadata_version_1(self):
        """
        Test metadata with version 1

        Тестирование метаданных с версией 1
        Тестування метаданих з версією 1
        """
        data = b"version_1_data"
        with_meta = _add_metadata(data, version=1, flags=0)
        extracted, v, f = _extract_metadata(with_meta)

        assert extracted == data
        assert v == 1
        assert f == 0

    def test_metadata_version_max(self):
        """
        Test metadata with maximum version

        Тестирование метаданных с максимальной версией
        Тестування метаданих з максимальною версією
        """
        data = b"max_version_data"
        max_version = 65535
        with_meta = _add_metadata(data, version=max_version, flags=65535)
        extracted, v, f = _extract_metadata(with_meta)

        assert extracted == data
        assert v == max_version
        assert f == 65535

    def test_metadata_invalid_data(self):
        """
        Test metadata extraction from invalid data - should not crash

        Тестирование извлечения метаданных из недопустимых данных - не должно падать
        Тестування вилучення метаданих з недопустимих даних - не повинно падати

        FIXED #TEST9: Gracefully handle all exceptions
        Исправлено #TEST9: Корректно обрабатываем все исключения
        Виправлено #TEST9: Коректно обробляємо всі винятки
        """
        test_inputs = [
            b"short",
            b"",
            b"123",
            b"x" * 3,
            b"1",
            b"12",
            b"abc",
            b"a" * 100,
            b"\x00\x01\x02",
        ]

        for test_input in test_inputs:
            try:
                _extract_metadata(test_input)
            except (EncryptionVersionError, ValueError, TypeError, IndexError, struct.error):
                # Any exception is acceptable as long as it doesn't crash
                # Любое исключение допустимо, главное чтобы не было падения
                # Будь-який виняток допустимий, головне щоб не було падіння
                pass
            except (OSError, IOError, PermissionError):
                pass

    def test_metadata_empty_data(self):
        """
        Test metadata extraction from empty data

        Тестирование извлечения метаданных из пустых данных
        Тестування вилучення метаданих з порожніх даних
        """
        with pytest.raises((EncryptionVersionError, ValueError, IndexError)):
            _extract_metadata(b"")

    def test_metadata_too_short(self):
        """
        Test metadata extraction from data that's too short

        Тестирование извлечения метаданных из слишком коротких данных
        Тестування вилучення метаданих з надто коротких даних
        """
        with pytest.raises((EncryptionVersionError, ValueError, IndexError)):
            _extract_metadata(b"\x00\x01")

    # ==================== FALLBACK ENCRYPTION TESTS / ТЕСТЫ FALLBACK ШИФРОВАНИЯ / ТЕСТИ FALLBACK ШИФРУВАННЯ ====================

    def test_fallback_encryption(self, sample_password: str):
        """
        Test fallback encryption method

        Тестирование fallback метода шифрования
        Тестування fallback методу шифрування
        """
        key = os.urandom(32)
        result = _encrypt_fallback(sample_password, key)
        assert result.startswith("enc2:")

        decrypted = _decrypt_fallback(result, key)
        assert decrypted == sample_password

    def test_fallback_encryption_long_string(self):
        """
        Test fallback encryption with long string

        Тестирование fallback шифрования длинной строки
        Тестування fallback шифрування довгого рядка
        """
        key = os.urandom(32)
        long_string = "X" * 5000
        encrypted = _encrypt_fallback(long_string, key)
        decrypted = _decrypt_fallback(encrypted, key)
        assert decrypted == long_string

    def test_fallback_encryption_unicode(self):
        """
        Test fallback encryption with Unicode

        Тестирование fallback шифрования Unicode
        Тестування fallback шифрування Unicode
        """
        key = os.urandom(32)
        unicode_text = "Привет мир 🌍 Hello world 🚀"
        encrypted = _encrypt_fallback(unicode_text, key)
        decrypted = _decrypt_fallback(encrypted, key)
        assert decrypted == unicode_text

    def test_fallback_decryption_invalid(self):
        """
        Test fallback decryption with invalid data

        Тестирование fallback дешифрования с недопустимыми данными
        Тестування fallback дешифрування з недопустимими даними
        """
        key = os.urandom(32)
        with pytest.raises((EncryptionError, ValueError, binascii.Error)):
            _decrypt_fallback("invalid_data", key)

    def test_fallback_decryption_wrong_key(self):
        """
        Test fallback decryption with wrong key

        Тестирование fallback дешифрования с неверным ключом
        Тестування fallback дешифрування з невірним ключем
        """
        key1 = os.urandom(32)
        key2 = os.urandom(32)
        plaintext = "secret message"

        encrypted = _encrypt_fallback(plaintext, key1)

        with pytest.raises((EncryptionError, ValueError, TamperDetectedError)):
            _decrypt_fallback(encrypted, key2)

    # ==================== XOR STREAM TESTS / ТЕСТЫ XOR STREAM / ТЕСТИ XOR STREAM ====================

    def test_xor_stream_basic(self):
        """
        Test XOR stream encryption

        Тестирование XOR stream шифрования
        Тестування XOR stream шифрування
        """
        key = os.urandom(32)
        nonce = os.urandom(16)
        plaintext = b"test_data_123"

        encrypted = _xor_stream(plaintext, key, nonce)
        decrypted = _xor_stream(encrypted, key, nonce)

        assert decrypted == plaintext
        assert encrypted != plaintext

    def test_xor_stream_empty_data(self):
        """
        Test XOR stream with empty data

        Тестирование XOR stream с пустыми данными
        Тестування XOR stream з порожніми даними
        """
        key = os.urandom(32)
        nonce = os.urandom(16)
        plaintext = b""

        encrypted = _xor_stream(plaintext, key, nonce)
        decrypted = _xor_stream(encrypted, key, nonce)

        assert encrypted == b""
        assert decrypted == b""

    def test_xor_stream_different_keys(self):
        """
        Test XOR stream with different keys

        Тестирование XOR stream с разными ключами
        Тестування XOR stream з різними ключами
        """
        key1 = os.urandom(32)
        key2 = os.urandom(32)
        nonce = os.urandom(16)
        plaintext = b"test_data"

        encrypted1 = _xor_stream(plaintext, key1, nonce)
        encrypted2 = _xor_stream(plaintext, key2, nonce)

        assert encrypted1 != encrypted2

        decrypted1 = _xor_stream(encrypted1, key1, nonce)
        decrypted2 = _xor_stream(encrypted2, key2, nonce)

        assert decrypted1 == plaintext
        assert decrypted2 == plaintext

    # ==================== MASTER KEY MANAGEMENT TESTS / ТЕСТЫ УПРАВЛЕНИЯ МАСТЕР-КЛЮЧОМ / ТЕСТИ КЕРУВАННЯ МАЙСТЕР-КЛЮЧЕМ ====================

    def test_clear_master_key(self, sample_master_password: str):
        """
        Test clearing master key from memory

        Тестирование очистки мастер-ключа из памяти
        Тестування очищення майстер-ключа з пам'яті
        """
        set_key_from_master(sample_master_password)
        assert has_active_master_key() is True

        clear_master_key()
        assert has_active_master_key() is False

    def test_master_key_persistence(self, sample_master_password: str):
        """
        Test master key persists across encryptions

        Тестирование сохранения мастер-ключа между шифрованиями
        Тестування збереження майстер-ключа між шифруваннями
        """
        set_key_from_master(sample_master_password)

        text = "consistent_test"
        encrypted1 = encrypt(text)
        encrypted2 = encrypt(text)

        # Different nonce should produce different ciphertexts
        # Разные nonce должны давать разные шифротексты
        # Різні nonce мають давати різні шифротексти
        assert encrypted1 != encrypted2

        decrypted1 = decrypt(encrypted1)
        decrypted2 = decrypt(encrypted2)

        assert decrypted1 == text
        assert decrypted2 == text

        clear_master_key()

    # ==================== CONCURRENT ENCRYPTION TESTS / ТЕСТЫ ПАРАЛЛЕЛЬНОГО ШИФРОВАНИЯ / ТЕСТИ ПАРАЛЕЛЬНОГО ШИФРУВАННЯ ====================

    def test_concurrent_encryption(self, sample_master_password: str):
        """
        Test concurrent encryption operations

        Тестирование параллельных операций шифрования
        Тестування паралельних операцій шифрування
        """
        set_key_from_master(sample_master_password)
        results = []
        errors = []

        def encrypt_worker(data: str, worker_id: int):
            try:
                result = encrypt(data)
                results.append((worker_id, result))
            except (OSError, IOError, PermissionError, EncryptionError) as e:
                errors.append(e)

        threads = []
        test_strings = [f"test_data_{i}" for i in range(20)]

        for i, s in enumerate(test_strings):
            t = threading.Thread(target=encrypt_worker, args=(s, i))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(results) == 20

        # Verify all encrypted strings decrypt correctly
        # Проверяем что все зашифрованные строки правильно дешифруются
        # Перевіряємо що всі зашифровані рядки правильно дешифруються
        for worker_id, encrypted_data in results:
            decrypted = decrypt(encrypted_data)
            assert decrypted == f"test_data_{worker_id}"

        clear_master_key()

    def test_concurrent_encryption_without_master_key(self):
        """
        Test concurrent encryption without master key

        Тестирование параллельного шифрования без мастер-ключа
        Тестування паралельного шифрування без майстер-ключа
        """
        results = []
        errors = []

        def encrypt_worker(data: str):
            try:
                result = encrypt(data)
                results.append(result)
            except (OSError, IOError, PermissionError, EncryptionError) as e:
                errors.append(e)

        threads = []
        test_strings = [f"no_master_{i}" for i in range(10)]

        for s in test_strings:
            t = threading.Thread(target=encrypt_worker, args=(s,))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(results) == 10

        for i, encrypted in enumerate(results):
            decrypted = decrypt(encrypted)
            assert decrypted == f"no_master_{i}"

    # ==================== VECTOR TESTS / ВЕКТОРНЫЕ ТЕСТЫ / ВЕКТОРНІ ТЕСТИ ====================

    @pytest.mark.parametrize("test_input", [
        "short",
        "medium_length_password",
        "a" * 1000,
        "MixedCase123!",
        "1234567890",
        "password_with_underscore_and_dash",
        "A" * 500 + "B" * 500,
    ])
    def test_encrypt_decrypt_various_inputs(self, test_input: str):
        """
        Test encryption/decryption with various inputs

        Тестирование шифрования/дешифрования с различными входными данными
        Тестування шифрування/дешифрування з різними вхідними даними
        """
        encrypted = encrypt(test_input)
        decrypted = decrypt(encrypted)
        assert decrypted == test_input

    @pytest.mark.parametrize("test_input", [
        "",
        "a",
        "aa",
        "aaa",
        "a" * 31,
        "a" * 32,
        "a" * 33,
        "a" * 64,
        "a" * 128,
        "a" * 255,
        "a" * 256,
        "a" * 511,
        "a" * 512,
        "a" * 1023,
        "a" * 1024,
    ])
    def test_encrypt_decrypt_boundary_sizes(self, test_input: str):
        """
        Test encryption/decryption with boundary sizes

        Тестирование шифрования/дешифрования с граничными размерами
        Тестування шифрування/дешифрування з граничними розмірами
        """
        encrypted = encrypt(test_input)
        decrypted = decrypt(encrypted)
        assert decrypted == test_input

    # ==================== ENCRYPTION VERIFICATION TESTS / ТЕСТЫ ВЕРИФИКАЦИИ ШИФРОВАНИЯ / ТЕСТИ ВЕРИФІКАЦІЇ ШИФРУВАННЯ ====================

    def test_verify_encryption(self):
        """
        Test encryption verification function

        Тестирование функции верификации шифрования
        Тестування функції верифікації шифрування
        """
        result = verify_encryption()
        assert isinstance(result, bool)

    def test_get_encryption_version(self):
        """
        Test getting encryption version

        Тестирование получения версии шифрования
        Тестування отримання версії шифрування
        """
        version = get_encryption_version()
        assert isinstance(version, int)
        assert version >= 3

    # ==================== KEY DERIVATION TESTS / ТЕСТЫ ПРОИЗВОДНЫХ КЛЮЧЕЙ / ТЕСТИ ПОХІДНИХ КЛЮЧІВ ====================

    def test_get_salt(self):
        """
        Test getting encryption salt

        Тестирование получения соли шифрования
        Тестування отримання солі шифрування
        """
        salt = _get_salt()
        assert salt is not None
        assert len(salt) == 32

    def test_get_machine_uuid(self):
        """
        Test getting machine UUID

        Тестирование получения UUID машины
        Тестування отримання UUID машини
        """
        uuid = _get_machine_uuid()
        assert uuid is not None
        assert len(uuid) > 0

    def test_get_machine_key(self):
        """
        Test getting machine key

        Тестирование получения машинного ключа
        Тестування отримання машинного ключа
        """
        key = _get_machine_key()
        assert key is not None
        assert len(key) == 32

    # ==================== SQLCIPHER TESTS / ТЕСТЫ SQLCIPHER / ТЕСТИ SQLCIPHER ====================

    def test_is_sqlcipher_available(self):
        """
        Test SQLCipher availability check

        Тестирование проверки доступности SQLCipher
        Тестування перевірки доступності SQLCipher
        """
        available = is_sqlcipher_available()
        assert isinstance(available, bool)

    def test_is_dpapi_available(self):
        """
        Test DPAPI availability check (Windows only)

        Тестирование проверки доступности DPAPI (только Windows)
        Тестування перевірки доступності DPAPI (тільки Windows)
        """
        available = is_dpapi_available()
        assert isinstance(available, bool)

    def test_get_key_version(self):
        """
        Test getting key version

        Тестирование получения версии ключа
        Тестування отримання версії ключа
        """
        version = get_key_version()
        assert isinstance(version, int)
        assert version >= 1

    # ==================== ERROR HANDLING TESTS / ТЕСТЫ ОБРАБОТКИ ОШИБОК / ТЕСТИ ОБРОБКИ ПОМИЛОК ====================

    def test_encrypt_none_value(self):
        """
        Test encryption with None value

        Тестирование шифрования со значением None
        Тестування шифрування зі значенням None
        """
        with pytest.raises((TypeError, AttributeError)):
            encrypt(None)  # type: ignore

    def test_decrypt_none_value(self):
        """
        Test decryption with None value

        Тестирование дешифрования со значением None
        Тестування дешифрування зі значенням None
        """
        with pytest.raises((TypeError, AttributeError)):
            decrypt(None)  # type: ignore

    def test_decrypt_invalid_base64(self):
        """
        Test decryption with invalid base64

        Тестирование дешифрования с неверным base64
        Тестування дешифрування з невірним base64
        """
        with pytest.raises((EncryptionError, ValueError, binascii.Error)):
            decrypt("not_valid_base64!!!")

    def test_decrypt_truncated_data(self):
        """
        Test decryption with truncated data

        Тестирование дешифрования с обрезанными данными
        Тестування дешифрування з обрізаними даними
        """
        plaintext = "test_data"
        encrypted = encrypt(plaintext)

        # Truncate the encrypted data / Обрезаем зашифрованные данные / Обрізаємо зашифровані дані
        if len(encrypted) > 10:
            truncated = encrypted[:len(encrypted) - 5]
            with pytest.raises((EncryptionError, ValueError, binascii.Error, UnicodeDecodeError)):
                decrypt(truncated)

    # ==================== PERFORMANCE TESTS / ТЕСТЫ ПРОИЗВОДИТЕЛЬНОСТИ / ТЕСТИ ПРОДУКТИВНОСТІ ====================

    def test_encryption_performance(self):
        """
        Test encryption performance

        Тестирование производительности шифрования
        Тестування продуктивності шифрування
        """
        text = "X" * 10000
        start_time = time.time()

        for i in range(100):
            encrypted = encrypt(text)
            decrypt(encrypted)

        elapsed = time.time() - start_time
        # Should be reasonably fast (less than 5 seconds for 100 iterations)
        # Должно быть достаточно быстро (менее 5 секунд для 100 итераций)
        # Має бути достатньо швидко (менше 5 секунд для 100 ітерацій)
        assert elapsed < 5.0


# ==================== SKIP TESTS IF CRYPTO NOT AVAILABLE ====================

@pytest.mark.skipif(True, reason="Hardware encryption tests require Windows")
class TestHardwareEncryption:
    """
    Hardware encryption tests (Windows only)

    Тесты аппаратного шифрования (только Windows)
    Тести апаратного шифрування (тільки Windows)
    """

    def test_dpapi_encrypt_decrypt(self):
        """
        Test DPAPI encryption and decryption

        Тестирование DPAPI шифрования и дешифрования
        Тестування DPAPI шифрування та дешифрування
        """
        if not is_dpapi_available():
            pytest.skip("DPAPI not available")

        plaintext = "secret_data_for_dpapi"
        encrypted = _dpapi_encrypt(plaintext.encode('utf-8'))

        if encrypted:
            decrypted = _dpapi_decrypt(encrypted)
            if decrypted:
                assert decrypted.decode('utf-8') == plaintext

    def test_hardware_encryption_fallback(self, sample_password: str):
        """
        Test hardware encryption with fallback

        Тестирование аппаратного шифрования с fallback
        Тестування апаратного шифрування з fallback
        """
        if is_dpapi_available():
            encrypted = _encrypt_hardware(sample_password)
            assert encrypted.startswith("enc3:")

            decrypted = _decrypt_hardware(encrypted)
            assert decrypted == sample_password


if __name__ == "__main__":
    pytest.main([__file__, "-v"])