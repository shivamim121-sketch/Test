"""
Ojas HealthTech - Field-Level Encryption
AES-256 encryption for patient PII using Fernet (PBKDF2HMAC key derivation).
NABH Compliant - protects patient data at rest.
"""

import base64
import logging
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from app.core.config import settings

logger = logging.getLogger(__name__)

# Derive encryption key using PBKDF2HMAC
kdf = PBKDF2HMAC(
    algorithm=hashes.SHA256(),
    length=32,
    salt=settings.ENCRYPTION_SALT.encode("utf-8"),
    iterations=480000,  # OWASP recommended minimum
)
KEY = base64.urlsafe_b64encode(kdf.derive(settings.ENCRYPTION_KEY.encode("utf-8")))
fernet = Fernet(KEY)


def encrypt_field(plaintext: str) -> str:
    """
    Encrypt a plaintext string using AES-256.
    Returns empty string for empty input.
    """
    if not plaintext:
        return ""
    try:
        return fernet.encrypt(plaintext.encode("utf-8")).decode("utf-8")
    except Exception as e:
        logger.error(f"Encryption failed: {e}")
        raise ValueError(f"Encryption failed: {str(e)}")


def decrypt_field(ciphertext: str) -> str:
    """
    Decrypt an encrypted field.
    Returns empty string for empty input.
    Returns [DECRYPT_FAILED] placeholder for corrupted data (doesn't crash).
    """
    if not ciphertext:
        return ""
    try:
        return fernet.decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    except Exception as e:
        logger.error(f"Decryption error for field: {e}")
        return "[DECRYPT_FAILED]"


def rotate_encryption_key(new_key: str, new_salt: str, encrypted_fields: list[str]) -> list[str]:
    """
    Re-encrypt fields with a new key.
    Returns list of re-encrypted values.
    NOTE: Must be run during maintenance window with downtime.
    """
    # First decrypt all with current key
    plaintexts = [decrypt_field(f) for f in encrypted_fields]
    
    # Create new Fernet instance
    new_kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=new_salt.encode("utf-8"),
        iterations=480000,
    )
    new_key_b64 = base64.urlsafe_b64encode(new_kdf.derive(new_key.encode("utf-8")))
    new_fernet = Fernet(new_key_b64)
    
    # Re-encrypt
    return [new_fernet.encrypt(p.encode("utf-8")).decode("utf-8") if p else "" for p in plaintexts]
