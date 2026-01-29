import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.config import get_settings


def _get_key() -> bytes:
    settings = get_settings()
    key = settings.ciec_encryption_key
    if not key:
        raise ValueError("CIEC_ENCRYPTION_KEY not set")
    key_bytes = key.encode("utf-8")
    if len(key_bytes) != 32:
        raise ValueError("CIEC_ENCRYPTION_KEY must be exactly 32 bytes")
    return key_bytes


def encrypt_ciec(plaintext: str) -> str:
    """
    Encrypt CIEC password using AES-256-GCM.
    Returns base64-encoded string containing nonce + ciphertext.
    """
    key = _get_key()
    aesgcm = AESGCM(key)

    nonce = os.urandom(12)  # 96-bit nonce for GCM
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)

    # Combine nonce + ciphertext
    combined = nonce + ciphertext
    return base64.b64encode(combined).decode("utf-8")


def decrypt_ciec(encrypted: str) -> str:
    """
    Decrypt CIEC password encrypted with AES-256-GCM.
    Expects base64-encoded string containing nonce + ciphertext.
    """
    key = _get_key()
    aesgcm = AESGCM(key)

    combined = base64.b64decode(encrypted.encode("utf-8"))
    nonce = combined[:12]
    ciphertext = combined[12:]

    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext.decode("utf-8")
