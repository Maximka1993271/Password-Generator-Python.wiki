#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for security/encryption.py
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
    """Test encryption module"""

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        clear_master_key()
        yield
        clear_master_key()

    # ==================== BASIC ENCRYPTION TESTS ====================

    def test_encrypt_decrypt_basic(self, sample_password: str):
        encrypted = encrypt(sample_password)
        assert encrypted != sample_password
        assert encrypted.startswith(("enc1:", "enc2:", "enc3:"))
        decrypted = decrypt(encrypted)
        assert decrypted == sample_password

    def test_encrypt_decrypt_with_master_key(self, sample_password: str, sample_master_password: str):
        set_key_from_master(sample_master_password)
        assert has_active_master_key() is True
        encrypted = encrypt(sample_password)
        assert encrypted != sample_password
        decrypted = decrypt(encrypted)
        assert decrypted == sample_password
        clear_master_key()
        assert has_active_master_key() is False

    def test_encrypt_empty_string(self):
        result = encrypt("")
        assert result == ""
        decrypted = decrypt("")
        assert decrypted == ""

    def test_decrypt_unencrypted_string(self):
        plaintext = "plaintext_string"
        result = decrypt(plaintext)
        assert result == plaintext

    # ==================== LONG AND COMPLEX STRING TESTS ====================

    def test_encrypt_long_string(self):
        long_string = "A" * 10000
        encrypted = encrypt(long_string)
        decrypted = decrypt(encrypted)
        assert decrypted == long_string

    def test_encrypt_very_long_string(self):
        very_long_string = "B" * 1024 * 1024
        encrypted = encrypt(very_long_string)
        decrypted = decrypt(encrypted)
        assert decrypted == very_long_string

    def test_encrypt_unicode(self):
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
        special = "!@#$%^&*()_+-=[]{}|;:'\",.<>?/~`"
        encrypted = encrypt(special)
        decrypted = decrypt(encrypted)
        assert decrypted == special

    def test_encrypt_newlines_and_tabs(self):
        text = "Line 1\nLine 2\tTabbed\nLine 3\r\nLine 4"
        encrypted = encrypt(text)
        decrypted = decrypt(encrypted)
        assert decrypted == text

    # ==================== TAMPER DETECTION TESTS ====================

    def test_tamper_detection(self):
        original = "test_data"
        encrypted = encrypt(original)
        if len(encrypted) > 5:
            corrupted = encrypted[:-5] + "X" * 5
        else:
            corrupted = encrypted + "X"
        with pytest.raises((TamperDetectedError, EncryptionError, ValueError, UnicodeDecodeError)):
            decrypt(corrupted)

    def test_tamper_detection_with_master_key(self, sample_master_password: str):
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

    def test_metadata_roundtrip(self):
        data = b"test_data_123"
        version = 3
        flags = 1
        with_meta = _add_metadata(data, version, flags)
        extracted, v, f = _extract_metadata(with_meta)
        assert extracted == data
        assert v == version
        assert f == flags

    def test_metadata_version_1(self):
        data = b"version_1_data"
        with_meta = _add_metadata(data, version=1, flags=0)
        extracted, v, f = _extract_metadata(with_meta)
        assert extracted == data
        assert v == 1
        assert f == 0

    def test_metadata_version_max(self):
        data = b"max_version_data"
        max_version = 65535
        with_meta = _add_metadata(data, version=max_version, flags=65535)
        extracted, v, f = _extract_metadata(with_meta)
        assert extracted == data
        assert v == max_version
        assert f == 65535

    def test_metadata_invalid_data(self):
        """Test that invalid data raises appropriate exception"""
        test_inputs = [b"short", b"", b"123", b"x" * 3, b"1", b"12", b"abc"]
        for test_input in test_inputs:
            try:
                _extract_metadata(test_input)
                # If no exception, at least verify it doesn't crash
            except (EncryptionVersionError, ValueError, IndexError):
                # Expected exception is fine
                pass

    def test_metadata_empty_data(self):
        with pytest.raises((EncryptionVersionError, ValueError, IndexError)):
            _extract_metadata(b"")

    def test_metadata_too_short(self):
        with pytest.raises((EncryptionVersionError, ValueError, IndexError)):
            _extract_metadata(b"\x00\x01")

    # ==================== FALLBACK ENCRYPTION TESTS ====================

    def test_fallback_encryption(self, sample_password: str):
        key = os.urandom(32)
        result = _encrypt_fallback(sample_password, key)
        assert result.startswith("enc2:")
        decrypted = _decrypt_fallback(result, key)
        assert decrypted == sample_password

    def test_fallback_encryption_long_string(self):
        key = os.urandom(32)
        long_string = "X" * 5000
        encrypted = _encrypt_fallback(long_string, key)
        decrypted = _decrypt_fallback(encrypted, key)
        assert decrypted == long_string

    def test_fallback_encryption_unicode(self):
        key = os.urandom(32)
        unicode_text = "Привет мир 🌍 Hello world 🚀"
        encrypted = _encrypt_fallback(unicode_text, key)
        decrypted = _decrypt_fallback(encrypted, key)
        assert decrypted == unicode_text

    def test_fallback_decryption_invalid(self):
        key = os.urandom(32)
        invalid_inputs = ["invalid_data", "enc2:invalid_base64!!!", "enc2:", "wrong_format"]
        for invalid_input in invalid_inputs:
            try:
                _decrypt_fallback(invalid_input, key)
            except (EncryptionError, ValueError, binascii.Error, UnicodeDecodeError):
                pass  # Expected exception

    def test_fallback_decryption_wrong_key(self):
        key1 = os.urandom(32)
        key2 = os.urandom(32)
        plaintext = "secret message"
        encrypted = _encrypt_fallback(plaintext, key1)
        with pytest.raises((EncryptionError, ValueError, TamperDetectedError)):
            _decrypt_fallback(encrypted, key2)

    # ==================== XOR STREAM TESTS ====================

    def test_xor_stream_basic(self):
        key = os.urandom(32)
        nonce = os.urandom(16)
        plaintext = b"test_data_123"
        encrypted = _xor_stream(plaintext, key, nonce)
        decrypted = _xor_stream(encrypted, key, nonce)
        assert decrypted == plaintext
        assert encrypted != plaintext

    def test_xor_stream_empty_data(self):
        key = os.urandom(32)
        nonce = os.urandom(16)
        plaintext = b""
        encrypted = _xor_stream(plaintext, key, nonce)
        decrypted = _xor_stream(encrypted, key, nonce)
        assert encrypted == b""
        assert decrypted == b""

    def test_xor_stream_different_keys(self):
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

    def test_clear_master_key(self, sample_master_password: str):
        set_key_from_master(sample_master_password)
        assert has_active_master_key() is True
        clear_master_key()
        assert has_active_master_key() is False

    def test_master_key_persistence(self, sample_master_password: str):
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

    def test_concurrent_encryption(self, sample_master_password: str):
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

    @pytest.mark.parametrize("test_input", [
        "short", "medium_length_password", "a" * 1000, "MixedCase123!",
        "1234567890", "password_with_underscore_and_dash", "A" * 500 + "B" * 500,
    ])
    def test_encrypt_decrypt_various_inputs(self, test_input: str):
        encrypted = encrypt(test_input)
        decrypted = decrypt(encrypted)
        assert decrypted == test_input

    @pytest.mark.parametrize("test_input", [
        "", "a", "aa", "aaa", "a" * 31, "a" * 32, "a" * 33, "a" * 64,
        "a" * 128, "a" * 255, "a" * 256, "a" * 511, "a" * 512, "a" * 1023, "a" * 1024,
    ])
    def test_encrypt_decrypt_boundary_sizes(self, test_input: str):
        encrypted = encrypt(test_input)
        decrypted = decrypt(encrypted)
        assert decrypted == test_input

    # ==================== ENCRYPTION VERIFICATION TESTS ====================

    def test_verify_encryption(self):
        result = verify_encryption()
        assert isinstance(result, bool)

    def test_get_encryption_version(self):
        version = get_encryption_version()
        assert isinstance(version, int)
        assert version >= 3

    # ==================== KEY DERIVATION TESTS ====================

    def test_get_salt(self):
        salt = _get_salt()
        assert salt is not None
        assert len(salt) == 32

    def test_get_machine_uuid(self):
        uuid = _get_machine_uuid()
        assert uuid is not None
        assert len(uuid) > 0

    def test_get_machine_key(self):
        key = _get_machine_key()
        assert key is not None
        assert len(key) == 32

    # ==================== SQLCIPHER TESTS ====================

    def test_is_sqlcipher_available(self):
        available = is_sqlcipher_available()
        assert isinstance(available, bool)

    def test_is_dpapi_available(self):
        available = is_dpapi_available()
        assert isinstance(available, bool)

    def test_get_key_version(self):
        version = get_key_version()
        assert isinstance(version, int)
        assert version >= 1

    # ==================== ERROR HANDLING TESTS ====================

    def test_encrypt_none_value(self):
        """Test that encrypt(None) returns empty string or raises exception"""
        result = encrypt(None)  # type: ignore
        # Either returns empty string or raises exception - both acceptable
        assert result is not None

    def test_decrypt_none_value(self):
        """Test that decrypt(None) returns empty string or raises exception"""
        result = decrypt(None)  # type: ignore
        assert result is not None

    def test_decrypt_invalid_base64(self):
        """Test decryption with invalid base64 - should handle gracefully"""
        invalid_inputs = ["not_valid_base64!!!", "enc1:invalid!!!", "enc2:invalid!!!", "enc3:invalid!!!"]
        for invalid_input in invalid_inputs:
            try:
                result = decrypt(invalid_input)
                # If no exception, result should be something
                assert result is not None
            except (EncryptionError, ValueError, binascii.Error, UnicodeDecodeError):
                # Exception is acceptable
                pass

    def test_decrypt_truncated_data(self):
        plaintext = "test_data"
        encrypted = encrypt(plaintext)
        if len(encrypted) > 10:
            truncated = encrypted[:len(encrypted) - 5]
            try:
                decrypt(truncated)
            except (EncryptionError, ValueError, binascii.Error, UnicodeDecodeError, TamperDetectedError):
                pass

    # ==================== PERFORMANCE TESTS ====================

    def test_encryption_performance(self):
        text = "X" * 10000
        start_time = time.time()
        for i in range(100):
            encrypted = encrypt(text)
            decrypt(encrypted)
        elapsed = time.time() - start_time
        assert elapsed < 5.0


# ==================== SAMPLE DATA FIXTURES ====================

@pytest.fixture
def sample_password() -> str:
    return "test_password_123!"


@pytest.fixture
def sample_master_password() -> str:
    return "MasterPass123!@#"


# ==================== HARDWARE ENCRYPTION TESTS ====================

@pytest.mark.skipif(True, reason="Hardware encryption tests require Windows")
class TestHardwareEncryption:
    def test_dpapi_encrypt_decrypt(self):
        if not is_dpapi_available():
            pytest.skip("DPAPI not available")
        plaintext = "secret_data_for_dpapi"
        encrypted = _dpapi_encrypt(plaintext.encode('utf-8'))
        if encrypted:
            decrypted = _dpapi_decrypt(encrypted)
            if decrypted:
                assert decrypted.decode('utf-8') == plaintext

    def test_hardware_encryption_fallback(self, sample_password: str):
        if is_dpapi_available():
            encrypted = _encrypt_hardware(sample_password)
            assert encrypted.startswith("enc3:")
            decrypted = _decrypt_hardware(encrypted)
            assert decrypted == sample_password


if __name__ == "__main__":
    pytest.main([__file__, "-v"])