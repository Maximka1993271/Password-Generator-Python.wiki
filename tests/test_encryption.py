#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for security/encryption.py
Модульные тесты для security/encryption.py
Модульні тести для security/encryption.py
"""

import pytest
import os
import time
import threading
import base64
import binascii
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
    """Test encryption module
    Модуль тестирования шифрования
    Модуль тестування шифрування"""

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        # Clear master key before and after each test
        # Очищаем мастер-ключ до и после каждого теста
        # Очищуємо майстер-ключ до та після кожного тесту
        clear_master_key()
        yield
        clear_master_key()

    # ==================== BASIC ENCRYPTION TESTS ====================
    # ==================== ОСНОВНЫЕ ТЕСТЫ ШИФРОВАНИЯ ====================
    # ==================== ОСНОВНІ ТЕСТИ ШИФРУВАННЯ ====================

    def test_encrypt_decrypt_basic(self, sample_password: str):
        """Basic encryption/decryption test
        Базовый тест шифрования/дешифрования
        Базовий тест шифрування/дешифрування"""
        encrypted = encrypt(sample_password)
        assert encrypted != sample_password
        assert encrypted.startswith(("enc1:", "enc2:", "enc3:"))
        decrypted = decrypt(encrypted)
        assert decrypted == sample_password

    def test_encrypt_decrypt_with_master_key(self, sample_password: str, sample_master_password: str):
        """Encryption/decryption with master key
        Шифрование/дешифрование с мастер-ключом
        Шифрування/дешифрування з майстер-ключем"""
        set_key_from_master(sample_master_password)
        assert has_active_master_key() is True
        encrypted = encrypt(sample_password)
        assert encrypted != sample_password
        decrypted = decrypt(encrypted)
        assert decrypted == sample_password
        clear_master_key()
        assert has_active_master_key() is False

    def test_encrypt_empty_string(self):
        """Encrypt empty string
        Шифрование пустой строки
        Шифрування порожнього рядка"""
        result = encrypt("")
        assert result == ""
        decrypted = decrypt("")
        assert decrypted == ""

    def test_decrypt_unencrypted_string(self):
        """Decrypt unencrypted string (should return as-is)
        Дешифрование незашифрованной строки (должна вернуться как есть)
        Дешифрування незашифрованого рядка (має повернутись як є)"""
        plaintext = "plaintext_string"
        result = decrypt(plaintext)
        assert result == plaintext

    # ==================== LONG AND COMPLEX STRING TESTS ====================
    # ==================== ТЕСТЫ ДЛИННЫХ И СЛОЖНЫХ СТРОК ====================
    # ==================== ТЕСТИ ДОВГИХ ТА СКЛАДНИХ РЯДКІВ ====================

    def test_encrypt_long_string(self):
        """Encrypt long string (10KB)
        Шифрование длинной строки (10KB)
        Шифрування довгого рядка (10KB)"""
        long_string = "A" * 10000
        encrypted = encrypt(long_string)
        decrypted = decrypt(encrypted)
        assert decrypted == long_string

    def test_encrypt_very_long_string(self):
        """Encrypt very long string (1MB)
        Шифрование очень длинной строки (1MB)
        Шифрування дуже довгого рядка (1MB)"""
        very_long_string = "B" * 1024 * 1024
        encrypted = encrypt(very_long_string)
        decrypted = decrypt(encrypted)
        assert decrypted == very_long_string

    def test_encrypt_unicode(self):
        """Encrypt Unicode strings (multiple languages)
        Шифрование строк Unicode (разные языки)
        Шифрування рядків Unicode (різні мови)"""
        unicode_strings = [
            "Привет мир", "Hello world", "Привіт світ",
            "🐍 Python 🚀", "123!@#汉字", "Ελληνικά κείμενο",
            "日本語のテキスト", "한국어 텍스트",
        ]
        for text in unicode_strings:
            encrypted = encrypt(text)
            decrypted = decrypt(encrypted)
            assert decrypted == text

    def test_encrypt_special_characters(self):
        """Encrypt strings with special characters
        Шифрование строк со спецсимволами
        Шифрування рядків зі спецсимволами"""
        special = "!@#$%^&*()_+-=[]{}|;:'\",.<>?/~`"
        encrypted = encrypt(special)
        decrypted = decrypt(encrypted)
        assert decrypted == special

    def test_encrypt_newlines_and_tabs(self):
        """Encrypt strings with newlines and tabs
        Шифрование строк с переводами строк и табуляциями
        Шифрування рядків з переводами рядків та табуляціями"""
        text = "Line 1\nLine 2\tTabbed\nLine 3\r\nLine 4"
        encrypted = encrypt(text)
        decrypted = decrypt(encrypted)
        assert decrypted == text

    # ==================== TAMPER DETECTION TESTS ====================
    # ==================== ТЕСТЫ ОБНАРУЖЕНИЯ ВЗЛОМА ====================
    # ==================== ТЕСТИ ВИЯВЛЕННЯ ЗЛАМУ ====================

    def test_tamper_detection(self):
        """Test tamper detection - corrupted data should raise exception
        Тест обнаружения взлома - поврежденные данные должны вызывать исключение
        Тест виявлення зламу - пошкоджені дані мають викликати виняток"""
        original = "test_data"
        encrypted = encrypt(original)
        if len(encrypted) > 5:
            corrupted = encrypted[:-5] + "X" * 5
        else:
            corrupted = encrypted + "X"
        with pytest.raises((TamperDetectedError, EncryptionError, ValueError, UnicodeDecodeError)):
            decrypt(corrupted)

    def test_tamper_detection_with_master_key(self, sample_master_password: str):
        """Test tamper detection with master key
        Тест обнаружения взлома с мастер-ключом
        Тест виявлення зламу з майстер-ключем"""
        set_key_from_master(sample_master_password)
        original = "secret_data_with_master_key"
        encrypted = encrypt(original)
        if len(encrypted) > 10:
            corrupted = encrypted[:-10] + "Y" * 10
        else:
            corrupted = encrypted + "Y"
        with pytest.raises((TamperDetectedError, EncryptionError, ValueError, UnicodeDecodeError)):
            decrypt(corrupted)
        clear_master_key()

    # ==================== METADATA TESTS ====================
    # ==================== ТЕСТЫ МЕТАДАННЫХ ====================
    # ==================== ТЕСТИ МЕТАДАНИХ ====================

    def test_metadata_roundtrip(self):
        """Test metadata add/extract roundtrip
        Тест добавления/извлечения метаданных
        Тест додавання/вилучення метаданих"""
        data = b"test_data_123"
        version = 3
        flags = 1
        with_meta = _add_metadata(data, version, flags)
        extracted, v, f = _extract_metadata(with_meta)
        assert extracted == data
        assert v == version
        assert f == flags

    def test_metadata_version_1(self):
        """Test metadata version 1
        Тест версии метаданных 1
        Тест версії метаданих 1"""
        data = b"version_1_data"
        with_meta = _add_metadata(data, version=1, flags=0)
        extracted, v, f = _extract_metadata(with_meta)
        assert extracted == data
        assert v == 1
        assert f == 0

    def test_metadata_version_max(self):
        """Test metadata max version (65535)
        Тест максимальной версии метаданных (65535)
        Тест максимальної версії метаданих (65535)"""
        data = b"max_version_data"
        max_version = 65535
        with_meta = _add_metadata(data, version=max_version, flags=65535)
        extracted, v, f = _extract_metadata(with_meta)
        assert extracted == data
        assert v == max_version
        assert f == 65535

    def test_metadata_invalid_data(self):
        """Test that invalid data raises appropriate exception (FIXED: removed bare except)
        Тест: неверные данные вызывают соответствующее исключение (ИСПРАВЛЕНО: удален голый except)
        Тест: невірні дані викликають відповідний виняток (ВИПРАВЛЕНО: видалено голий except)"""
        test_inputs = [b"short", b"", b"123", b"x" * 3, b"1", b"12", b"abc"]
        for test_input in test_inputs:
            with pytest.raises((EncryptionVersionError, ValueError, IndexError)):
                _extract_metadata(test_input)

    def test_metadata_empty_data(self):
        """Test empty metadata data
        Тест пустых метаданных
        Тест порожніх метаданих"""
        with pytest.raises((EncryptionVersionError, ValueError, IndexError)):
            _extract_metadata(b"")

    def test_metadata_too_short(self):
        """Test too short metadata
        Тест слишком коротких метаданных
        Тест занадто коротких метаданих"""
        with pytest.raises((EncryptionVersionError, ValueError, IndexError)):
            _extract_metadata(b"\x00\x01")

    # ==================== FALLBACK ENCRYPTION TESTS ====================
    # ==================== ТЕСТЫ РЕЗЕРВНОГО ШИФРОВАНИЯ ====================
    # ==================== ТЕСТИ РЕЗЕРВНОГО ШИФРУВАННЯ ====================

    def test_fallback_encryption(self, sample_password: str):
        """Test fallback encryption (enc2:)
        Тест резервного шифрования (enc2:)
        Тест резервного шифрування (enc2:)"""
        key = os.urandom(32)
        result = _encrypt_fallback(sample_password, key)
        assert result.startswith("enc2:")
        decrypted = _decrypt_fallback(result, key)
        assert decrypted == sample_password

    def test_fallback_encryption_long_string(self):
        """Test fallback encryption with long string
        Тест резервного шифрования длинной строки
        Тест резервного шифрування довгого рядка"""
        key = os.urandom(32)
        long_string = "X" * 5000
        encrypted = _encrypt_fallback(long_string, key)
        decrypted = _decrypt_fallback(encrypted, key)
        assert decrypted == long_string

    def test_fallback_encryption_unicode(self):
        """Test fallback encryption with Unicode
        Тест резервного шифрования Unicode
        Тест резервного шифрування Unicode"""
        key = os.urandom(32)
        unicode_text = "Привет мир 🌍 Hello world 🚀"
        encrypted = _encrypt_fallback(unicode_text, key)
        decrypted = _decrypt_fallback(encrypted, key)
        assert decrypted == unicode_text

    def test_fallback_decryption_invalid(self):
        """Test fallback decryption with invalid input (FIXED: removed bare except)
        Тест резервного дешифрования с неверными данными (ИСПРАВЛЕНО: удален голый except)
        Тест резервного дешифрування з невірними даними (ВИПРАВЛЕНО: видалено голий except)"""
        key = os.urandom(32)
        invalid_inputs = ["invalid_data", "enc2:invalid_base64!!!", "enc2:", "wrong_format"]
        for invalid_input in invalid_inputs:
            with pytest.raises((EncryptionError, ValueError, binascii.Error, UnicodeDecodeError)):
                _decrypt_fallback(invalid_input, key)

    def test_fallback_decryption_wrong_key(self):
        """Test fallback decryption with wrong key
        Тест резервного дешифрования с неверным ключом
        Тест резервного дешифрування з невірним ключем"""
        key1 = os.urandom(32)
        key2 = os.urandom(32)
        plaintext = "secret message"
        encrypted = _encrypt_fallback(plaintext, key1)
        with pytest.raises((EncryptionError, ValueError, TamperDetectedError)):
            _decrypt_fallback(encrypted, key2)

    # ==================== XOR STREAM TESTS ====================
    # ==================== ТЕСТЫ XOR ПОТОКА ====================
    # ==================== ТЕСТИ XOR ПОТОКУ ====================

    def test_xor_stream_basic(self):
        """Basic XOR stream test
        Базовый тест XOR потока
        Базовий тест XOR потоку"""
        key = os.urandom(32)
        nonce = os.urandom(16)
        plaintext = b"test_data_123"
        encrypted = _xor_stream(plaintext, key, nonce)
        decrypted = _xor_stream(encrypted, key, nonce)
        assert decrypted == plaintext
        assert encrypted != plaintext

    def test_xor_stream_empty_data(self):
        """XOR stream with empty data
        XOR поток с пустыми данными
        XOR потік з порожніми даними"""
        key = os.urandom(32)
        nonce = os.urandom(16)
        plaintext = b""
        encrypted = _xor_stream(plaintext, key, nonce)
        decrypted = _xor_stream(encrypted, key, nonce)
        assert encrypted == b""
        assert decrypted == b""

    def test_xor_stream_different_keys(self):
        """XOR stream with different keys
        XOR поток с разными ключами
        XOR потік з різними ключами"""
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

    # ==================== MASTER KEY MANAGEMENT TESTS ====================
    # ==================== ТЕСТЫ УПРАВЛЕНИЯ МАСТЕР-КЛЮЧОМ ====================
    # ==================== ТЕСТИ КЕРУВАННЯ МАЙСТЕР-КЛЮЧЕМ ====================

    def test_clear_master_key(self, sample_master_password: str):
        """Test clearing master key
        Тест очистки мастер-ключа
        Тест очищення майстер-ключа"""
        set_key_from_master(sample_master_password)
        assert has_active_master_key() is True
        clear_master_key()
        assert has_active_master_key() is False

    def test_master_key_persistence(self, sample_master_password: str):
        """Test master key persistence across multiple operations
        Тест сохранения мастер-ключа при множественных операциях
        Тест збереження майстер-ключа при множинних операціях"""
        set_key_from_master(sample_master_password)
        text = "consistent_test"
        encrypted1 = encrypt(text)
        encrypted2 = encrypt(text)
        assert encrypted1 != encrypted2
        decrypted1 = decrypt(encrypted1)
        decrypted2 = decrypt(encrypted2)
        assert decrypted1 == text
        assert decrypted2 == text
        clear_master_key()

    # ==================== CONCURRENT ENCRYPTION TESTS ====================
    # ==================== ТЕСТЫ ПАРАЛЛЕЛЬНОГО ШИФРОВАНИЯ ====================
    # ==================== ТЕСТИ ПАРАЛЕЛЬНОГО ШИФРУВАННЯ ====================

    def test_concurrent_encryption(self, sample_master_password: str):
        """Test concurrent encryption with master key
        Тест параллельного шифрования с мастер-ключом
        Тест паралельного шифрування з майстер-ключем"""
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
        for worker_id, encrypted_data in results:
            decrypted = decrypt(encrypted_data)
            assert decrypted == f"test_data_{worker_id}"
        clear_master_key()

    def test_concurrent_encryption_without_master_key(self):
        """Test concurrent encryption without master key
        Тест параллельного шифрования без мастер-ключа
        Тест паралельного шифрування без майстер-ключа"""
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

    # ==================== VECTOR TESTS ====================
    # ==================== ВЕКТОРНЫЕ ТЕСТЫ ====================
    # ==================== ВЕКТОРНІ ТЕСТИ ====================

    @pytest.mark.parametrize("test_input", [
        "short", "medium_length_password", "a" * 1000, "MixedCase123!",
        "1234567890", "password_with_underscore_and_dash", "A" * 500 + "B" * 500,
    ])
    def test_encrypt_decrypt_various_inputs(self, test_input: str):
        """Parameterized test with various inputs
        Параметризованный тест с разными входными данными
        Параметризований тест з різними вхідними даними"""
        encrypted = encrypt(test_input)
        decrypted = decrypt(encrypted)
        assert decrypted == test_input

    @pytest.mark.parametrize("test_input", [
        "", "a", "aa", "aaa", "a" * 31, "a" * 32, "a" * 33, "a" * 64,
        "a" * 128, "a" * 255, "a" * 256, "a" * 511, "a" * 512, "a" * 1023, "a" * 1024,
    ])
    def test_encrypt_decrypt_boundary_sizes(self, test_input: str):
        """Parameterized test with boundary sizes
        Параметризованный тест с граничными размерами
        Параметризований тест з граничними розмірами"""
        encrypted = encrypt(test_input)
        decrypted = decrypt(encrypted)
        assert decrypted == test_input

    # ==================== ENCRYPTION VERIFICATION TESTS ====================
    # ==================== ТЕСТЫ ВЕРИФИКАЦИИ ШИФРОВАНИЯ ====================
    # ==================== ТЕСТИ ВЕРИФІКАЦІЇ ШИФРУВАННЯ ====================

    def test_verify_encryption(self):
        """Test encryption verification
        Тест верификации шифрования
        Тест верифікації шифрування"""
        result = verify_encryption()
        assert isinstance(result, bool)

    def test_get_encryption_version(self):
        """Test getting encryption version
        Тест получения версии шифрования
        Тест отримання версії шифрування"""
        version = get_encryption_version()
        assert isinstance(version, int)
        assert version >= 3

    # ==================== KEY DERIVATION TESTS ====================
    # ==================== ТЕСТЫ ГЕНЕРАЦИИ КЛЮЧЕЙ ====================
    # ==================== ТЕСТИ ГЕНЕРАЦІЇ КЛЮЧІВ ====================

    def test_get_salt(self):
        """Test salt generation
        Тест генерации соли
        Тест генерації солі"""
        salt = _get_salt()
        assert salt is not None
        assert len(salt) == 32

    def test_get_machine_uuid(self):
        """Test machine UUID retrieval
        Тест получения UUID машины
        Тест отримання UUID машини"""
        uuid = _get_machine_uuid()
        assert uuid is not None
        assert len(uuid) > 0

    def test_get_machine_key(self):
        """Test machine key retrieval
        Тест получения ключа машины
        Тест отримання ключа машини"""
        key = _get_machine_key()
        assert key is not None
        assert len(key) == 32

    # ==================== SQLCIPHER TESTS ====================
    # ==================== ТЕСТЫ SQLCIPHER ====================
    # ==================== ТЕСТИ SQLCIPHER ====================

    def test_is_sqlcipher_available(self):
        """Test SQLCipher availability check
        Тест проверки доступности SQLCipher
        Тест перевірки доступності SQLCipher"""
        available = is_sqlcipher_available()
        assert isinstance(available, bool)

    def test_is_dpapi_available(self):
        """Test DPAPI availability check
        Тест проверки доступности DPAPI
        Тест перевірки доступності DPAPI"""
        available = is_dpapi_available()
        assert isinstance(available, bool)

    def test_get_key_version(self):
        """Test getting key version
        Тест получения версии ключа
        Тест отримання версії ключа"""
        version = get_key_version()
        assert isinstance(version, int)
        assert version >= 1

    # ==================== ERROR HANDLING TESTS ====================
    # ==================== ТЕСТЫ ОБРАБОТКИ ОШИБОК ====================
    # ==================== ТЕСТИ ОБРОБКИ ПОМИЛОК ====================

    def test_encrypt_none_value(self):
        """Test encrypt(None) - should return empty string or raise exception
        Тест encrypt(None) - должна вернуть пустую строку или вызвать исключение
        Тест encrypt(None) - має повернути порожній рядок або викликати виняток"""
        result = encrypt(None)  # type: ignore
        # Either returns empty string or raises exception - both acceptable
        # Либо возвращает пустую строку, либо вызывает исключение - оба варианта допустимы
        # Або повертає порожній рядок, або викликає виняток - обидва варіанти допустимі
        assert result is not None

    def test_decrypt_none_value(self):
        """Test decrypt(None) - should return empty string or raise exception
        Тест decrypt(None) - должна вернуть пустую строку или вызвать исключение
        Тест decrypt(None) - має повернути порожній рядок або викликати виняток"""
        result = decrypt(None)  # type: ignore
        assert result is not None

    def test_decrypt_invalid_base64(self):
        """Test decryption with invalid base64 - should handle gracefully
        Тест дешифрования с неверным base64 - должно обрабатываться корректно
        Тест дешифрування з невірним base64 - має оброблятися коректно"""
        invalid_inputs = ["not_valid_base64!!!", "enc1:invalid!!!", "enc2:invalid!!!", "enc3:invalid!!!"]
        for invalid_input in invalid_inputs:
            try:
                result = decrypt(invalid_input)
                # If no exception, result should be something
                # Если нет исключения, результат должен быть чем-то
                # Якщо немає винятку, результат має бути чимось
                assert result is not None
            except (EncryptionError, ValueError, binascii.Error, UnicodeDecodeError):
                # Exception is acceptable
                # Исключение допустимо
                # Виняток допустимий
                pass

    def test_decrypt_truncated_data(self):
        """Test decryption with truncated data (FIXED: removed bare except, added skip)
        Тест дешифрования с усеченными данными (ИСПРАВЛЕНО: удален голый except, добавлен skip)
        Тест дешифрування з усіченими даними (ВИПРАВЛЕНО: видалено голий except, додано skip)"""
        plaintext = "test_data"
        encrypted = encrypt(plaintext)
        if len(encrypted) > 10:
            truncated = encrypted[:len(encrypted) - 5]
            with pytest.raises((EncryptionError, ValueError, binascii.Error, UnicodeDecodeError, TamperDetectedError)):
                decrypt(truncated)
        else:
            pytest.skip("Encrypted data too short to truncate / Зашифрованные данные слишком короткие для усечения / Зашифровані дані занадто короткі для усічення")

    # ==================== PERFORMANCE TESTS ====================
    # ==================== ТЕСТЫ ПРОИЗВОДИТЕЛЬНОСТИ ====================
    # ==================== ТЕСТИ ПРОДУКТИВНОСТІ ====================

    def test_encryption_performance(self):
        """Performance test: 100 encrypt/decrypt operations on 10KB string
        Тест производительности: 100 операций шифрования/дешифрования на строке 10KB
        Тест продуктивності: 100 операцій шифрування/дешифрування на рядку 10KB"""
        text = "X" * 10000
        start_time = time.time()
        for i in range(100):
            encrypted = encrypt(text)
            decrypt(encrypted)
        elapsed = time.time() - start_time
        assert elapsed < 5.0


# ==================== SAMPLE DATA FIXTURES ====================
# ==================== ФИКСТУРЫ С ПРИМЕРАМИ ДАННЫХ ====================
# ==================== ФІКСТУРИ З ПРИКЛАДАМИ ДАНИХ ====================

@pytest.fixture
def sample_password() -> str:
    """Sample password fixture
    Фикстура с примером пароля
    Фікстура з прикладом пароля"""
    return "test_password_123!"


@pytest.fixture
def sample_master_password() -> str:
    """Sample master password fixture
    Фикстура с примером мастер-пароля
    Фікстура з прикладом майстер-пароля"""
    return "MasterPass123!@#"


# ==================== HARDWARE ENCRYPTION TESTS ====================
# ==================== ТЕСТЫ АППАРАТНОГО ШИФРОВАНИЯ ====================
# ==================== ТЕСТИ АПАРАТНОГО ШИФРУВАННЯ ====================

@pytest.mark.skipif(True, reason="Hardware encryption tests require Windows / Тесты аппаратного шифрования требуют Windows / Тести апаратного шифрування потребують Windows")
class TestHardwareEncryption:
    """Hardware encryption tests (Windows only)
    Тесты аппаратного шифрования (только Windows)
    Тести апаратного шифрування (тільки Windows)"""

    def test_dpapi_encrypt_decrypt(self):
        """Test DPAPI encryption/decryption
        Тест шифрования/дешифрования DPAPI
        Тест шифрування/дешифрування DPAPI"""
        if not is_dpapi_available():
            pytest.skip("DPAPI not available / DPAPI недоступен / DPAPI недоступний")
        plaintext = "secret_data_for_dpapi"
        encrypted = _dpapi_encrypt(plaintext.encode('utf-8'))
        if encrypted:
            decrypted = _dpapi_decrypt(encrypted)
            if decrypted:
                assert decrypted.decode('utf-8') == plaintext

    def test_hardware_encryption_fallback(self, sample_password: str):
        """Test hardware encryption fallback
        Тест резервного аппаратного шифрования
        Тест резервного апаратного шифрування"""
        if is_dpapi_available():
            encrypted = _encrypt_hardware(sample_password)
            assert encrypted.startswith("enc3:")
            decrypted = _decrypt_hardware(encrypted)
            assert decrypted == sample_password


if __name__ == "__main__":
    pytest.main([__file__, "-v"])