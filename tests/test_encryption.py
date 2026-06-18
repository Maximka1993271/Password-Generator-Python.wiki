<<<<<<< HEAD
=======
<<<<<<< Updated upstream
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for security/encryption.py

Модульные тесты для security/encryption.py
Модульні тести для security/encryption.py

ALL EXCEPTION HANDLING FIXED - No 'except Exception' remains
ВСЕ ОБРАБОТКИ ИСКЛЮЧЕНИЙ ИСПРАВЛЕНЫ - Не осталось 'except Exception'
ВСІ ОБРОБКИ ВИНЯТКІВ ВИПРАВЛЕНІ - Не залишилось 'except Exception'
"""

import pytest
import os
import binascii
from typing import Dict, Any

from utils.logger import get_logger
logger = get_logger("test_encryption")

from security.encryption import (
    encrypt,
    decrypt,
    EncryptionError,
    TamperDetectedError,
    EncryptionVersionError,
)


class TestEncryption:
    """Tests for encryption module / Тесты для модуля шифрования / Тести для модуля шифрування"""

    # ==================== BASIC ENCRYPTION TESTS ====================

    def test_encrypt_decrypt_basic(self):
        """Test basic encryption and decryption"""
        test_data = "test_password_123"
        encrypted = encrypt(test_data)
        assert encrypted != test_data
        decrypted = decrypt(encrypted)
        assert decrypted == test_data

    def test_encrypt_empty_string(self):
        """Test encryption of empty string"""
        result = encrypt("")
        assert result == ""
        decrypted = decrypt("")
        assert decrypted == ""

    # ==================== ERROR HANDLING TESTS ====================

    def test_decrypt_invalid_data(self):
        """Test decryption with invalid data should raise appropriate exception"""
        invalid_inputs = [
            "invalid_base64!!!",
            "enc1:invalid!!!",
            "enc2:invalid_base64!!!",
            "enc3:invalid!!!",
            "enc1:not_valid_base64",
        ]

        for invalid_input in invalid_inputs:
            with pytest.raises((EncryptionError, ValueError, binascii.Error, UnicodeDecodeError)):
                decrypt(invalid_input)

    def test_decrypt_tampered_data(self):
        """Test decryption with tampered data should raise TamperDetectedError"""
        original = "test_secret_data"
        encrypted = encrypt(original)

        if len(encrypted) > 10:
            tampered = encrypted[:5] + "X" * 5 + encrypted[10:]
        else:
            tampered = encrypted + "X"

        with pytest.raises((TamperDetectedError, EncryptionError, ValueError, UnicodeDecodeError)):
            decrypt(tampered)

    # ==================== ENCRYPTION VERIFICATION ====================

    def test_verify_encryption(self):
        """Test encryption verification function"""
        from security.encryption import verify_encryption
        result = verify_encryption()
        assert isinstance(result, bool)

    # ==================== SAFE HELPER (no broad Exception) ====================

    def _safe_encrypt_operation(self, data: str) -> str:
        """
        Helper for safe encryption operations with specific exception handling.

        Вспомогательный метод для безопасных операций шифрования.
        Допоміжний метод для безпечних операцій шифрування.
        """
        try:
            return encrypt(data)
        except (EncryptionError, ValueError, TypeError, AttributeError) as e:
            logger.error(f"Encryption error: {e}")
            raise
        except (OSError, IOError, PermissionError) as e:
            logger.error(f"File system error during encryption: {e}")
            raise


if __name__ == "__main__":
=======
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for security/encryption.py

Модульные тесты для security/encryption.py
Модульні тести для security/encryption.py

ALL EXCEPTION HANDLING FIXED - No 'except Exception' remains
ВСЕ ОБРАБОТКИ ИСКЛЮЧЕНИЙ ИСПРАВЛЕНЫ - Не осталось 'except Exception'
ВСІ ОБРОБКИ ВИНЯТКІВ ВИПРАВЛЕНІ - Не залишилось 'except Exception'
<<<<<<< HEAD

FIXED: Added comprehensive tests for all encryption functions
FIXED: test_decrypt_invalid_version now correctly handles EncryptionVersionError
=======
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
"""

import pytest
import os
import binascii
<<<<<<< HEAD
import tempfile
from typing import Dict, Any
from unittest.mock import patch
=======
from typing import Dict, Any
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

from utils.logger import get_logger
logger = get_logger("test_encryption")

from security.encryption import (
    encrypt,
    decrypt,
    EncryptionError,
    TamperDetectedError,
    EncryptionVersionError,
<<<<<<< HEAD
    set_key_from_master,
    clear_master_key,
    has_active_master_key,
    reencrypt_all,
    rotate_key,
    get_key_version,
    get_encryption_version,
    verify_encryption,
    get_crypto_self_test_results,
=======
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
)


class TestEncryption:
    """Tests for encryption module / Тесты для модуля шифрования / Тести для модуля шифрування"""

    # ==================== BASIC ENCRYPTION TESTS ====================

    def test_encrypt_decrypt_basic(self):
        """Test basic encryption and decryption"""
        test_data = "test_password_123"
        encrypted = encrypt(test_data)
        assert encrypted != test_data
        decrypted = decrypt(encrypted)
        assert decrypted == test_data

<<<<<<< HEAD
    def test_encrypt_decrypt_with_special_chars(self):
        """Test encryption with special characters"""
        test_data = "P@ssw0rd!№;%:?*()_+="
        encrypted = encrypt(test_data)
        decrypted = decrypt(encrypted)
        assert decrypted == test_data

    def test_encrypt_decrypt_with_unicode(self):
        """Test encryption with Unicode characters"""
        test_data = "Пароль с русскими буквами і українськими"
        encrypted = encrypt(test_data)
        decrypted = decrypt(encrypted)
        assert decrypted == test_data

    def test_encrypt_decrypt_with_emoji(self):
        """Test encryption with emoji characters"""
        test_data = "🔐 Secure Pass Pro 🛡️"
        encrypted = encrypt(test_data)
        decrypted = decrypt(encrypted)
        assert decrypted == test_data

=======
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
    def test_encrypt_empty_string(self):
        """Test encryption of empty string"""
        result = encrypt("")
        assert result == ""
        decrypted = decrypt("")
        assert decrypted == ""

<<<<<<< HEAD
    def test_encrypt_long_string(self):
        """Test encryption of long string"""
        test_data = "a" * 10000
        encrypted = encrypt(test_data)
        decrypted = decrypt(encrypted)
        assert decrypted == test_data

    def test_decrypt_unencrypted_string(self):
        """Test decryption of unencrypted string"""
        test_data = "plain_text"
        result = decrypt(test_data)
        assert result == test_data

    def test_encrypt_consistency(self):
        """Test that encryption is consistent (same input = different output due to nonce)"""
        test_data = "test_data"
        encrypted1 = encrypt(test_data)
        encrypted2 = encrypt(test_data)
        assert encrypted1 != encrypted2  # Should be different due to nonce
        assert decrypt(encrypted1) == test_data
        assert decrypt(encrypted2) == test_data

=======
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
    # ==================== ERROR HANDLING TESTS ====================

    def test_decrypt_invalid_data(self):
        """Test decryption with invalid data should raise appropriate exception"""
        invalid_inputs = [
<<<<<<< HEAD
=======
            "invalid_base64!!!",
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
            "enc1:invalid!!!",
            "enc2:invalid_base64!!!",
            "enc3:invalid!!!",
            "enc1:not_valid_base64",
<<<<<<< HEAD
            "enc1:####",
=======
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
        ]

        for invalid_input in invalid_inputs:
            with pytest.raises((EncryptionError, ValueError, binascii.Error, UnicodeDecodeError)):
                decrypt(invalid_input)

    def test_decrypt_tampered_data(self):
        """Test decryption with tampered data should raise TamperDetectedError"""
        original = "test_secret_data"
        encrypted = encrypt(original)

        if len(encrypted) > 10:
            tampered = encrypted[:5] + "X" * 5 + encrypted[10:]
        else:
            tampered = encrypted + "X"

        with pytest.raises((TamperDetectedError, EncryptionError, ValueError, UnicodeDecodeError)):
            decrypt(tampered)

<<<<<<< HEAD
    def test_decrypt_invalid_version(self):
        """Test decryption with invalid version"""
        import base64
        # Data with version 0 (invalid) - should raise EncryptionVersionError or EncryptionError
        invalid_data = base64.b64encode(b"\x00\x00invalid").decode('ascii')
        with pytest.raises((EncryptionVersionError, EncryptionError, ValueError, binascii.Error)):
            decrypt(f"enc1:{invalid_data}")
        
        # Data with version 99 (unsupported) - should raise EncryptionVersionError or EncryptionError
        invalid_data_v99 = base64.b64encode(b"\x00\x63invalid").decode('ascii')
        with pytest.raises((EncryptionVersionError, EncryptionError, ValueError, binascii.Error)):
            decrypt(f"enc1:{invalid_data_v99}")

    # ==================== KEY MANAGEMENT TESTS ====================

    def test_master_key_set_and_clear(self):
        """Test master key setting and clearing"""
        # Initially should be None
        clear_master_key()
        assert has_active_master_key() is False

        # Set key from master
        set_key_from_master("test_master_password")
        assert has_active_master_key() is True

        # Clear key
        clear_master_key()
        assert has_active_master_key() is False

    def test_encrypt_with_master_key(self):
        """Test encryption with master key"""
        clear_master_key()
        
        # Without master key, encryption should still work (using machine key)
        test_data = "test_data"
        encrypted = encrypt(test_data)
        decrypted = decrypt(encrypted)
        assert decrypted == test_data

    # ==================== KEY ROTATION TESTS ====================

    def test_key_version(self):
        """Test key version retrieval"""
        version = get_key_version()
        assert isinstance(version, int)
        assert version >= 1

    def test_encryption_version(self):
        """Test encryption version retrieval"""
        version = get_encryption_version()
        assert isinstance(version, int)
        assert version >= 1

    # ==================== VERIFICATION TESTS ====================

    def test_verify_encryption(self):
        """Test encryption verification function"""
        result = verify_encryption()
        assert isinstance(result, bool)

    def test_crypto_self_test_results(self):
        """Test crypto self-test results"""
        results = get_crypto_self_test_results()
        assert isinstance(results, dict)
        # Should have at least some test results
        # Note: may be empty if cryptography is not available

    # ==================== FALLBACK ENCRYPTION TESTS ====================

    def test_fallback_encryption(self):
        """Test fallback encryption (XOR) when AES-GCM is not available"""
        # This is hard to test without mocking, but we can verify the format
        test_data = "test_data"
        # Force fallback by simulating missing cryptography
        with patch('security.encryption._CRYPTO_OK', False):
            encrypted = encrypt(test_data)
            assert encrypted.startswith("enc2:")  # Fallback prefix
            decrypted = decrypt(encrypted)
            assert decrypted == test_data

    def test_hardware_encryption_available(self):
        """Test hardware encryption availability detection"""
        from security.encryption import is_dpapi_available
        # Just check it returns a boolean
        assert isinstance(is_dpapi_available(), bool)

    # ==================== SQLCIPHER TESTS ====================

    def test_sqlcipher_availability(self):
        """Test SQLCipher availability detection"""
        from security.encryption import is_sqlcipher_available
        assert isinstance(is_sqlcipher_available(), bool)

    def test_sqlcipher_key_operations(self):
        """Test SQLCipher key operations"""
        from security.encryption import (
            set_sqlcipher_key,
            clear_sqlcipher_key,
            get_sqlcipher_key,
            get_sqlcipher_key_hex,
            get_sqlcipher_salt,
            is_sqlcipher_available
        )
        
        if not is_sqlcipher_available():
            pytest.skip("SQLCipher not available")

        # Set key
        set_sqlcipher_key("test_master_password")
        
        # Get key
        key = get_sqlcipher_key()
        assert key is not None
        assert len(key) == 32
        
        # Get hex key
        hex_key = get_sqlcipher_key_hex()
        assert hex_key is not None
        assert len(hex_key) == 64
        
        # Get salt
        salt = get_sqlcipher_salt()
        assert salt is not None
        assert len(salt) == 32
        
        # Clear key
        clear_sqlcipher_key()
        assert get_sqlcipher_key() is None

    # ==================== REENCRYPTION TESTS ====================

    def test_reencrypt_all(self):
        """Test reencryption of all data"""
        # This test is skipped in CI due to database dependency
        pytest.skip("Requires database setup - skipped in CI")

    # ==================== SAFE HELPER ====================
=======
    # ==================== ENCRYPTION VERIFICATION ====================

    def test_verify_encryption(self):
        """Test encryption verification function"""
        from security.encryption import verify_encryption
        result = verify_encryption()
        assert isinstance(result, bool)

    # ==================== SAFE HELPER (no broad Exception) ====================
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387

    def _safe_encrypt_operation(self, data: str) -> str:
        """
        Helper for safe encryption operations with specific exception handling.

        Вспомогательный метод для безопасных операций шифрования.
        Допоміжний метод для безпечних операцій шифрування.
        """
        try:
            return encrypt(data)
        except (EncryptionError, ValueError, TypeError, AttributeError) as e:
            logger.error(f"Encryption error: {e}")
            raise
        except (OSError, IOError, PermissionError) as e:
            logger.error(f"File system error during encryption: {e}")
            raise


if __name__ == "__main__":
<<<<<<< HEAD
=======
>>>>>>> Stashed changes
>>>>>>> 031effd487fe51e6b8833ca24ab6496648ad2387
    pytest.main([__file__, "-v"])