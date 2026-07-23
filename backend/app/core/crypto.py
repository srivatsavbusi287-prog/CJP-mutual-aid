import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.config import settings


def encrypt_pii(value: str, *, field: str) -> str:
    nonce = os.urandom(12)
    ciphertext = AESGCM(settings.encryption_key).encrypt(
        nonce,
        value.encode("utf-8"),
        field.encode("ascii"),
    )
    return base64.urlsafe_b64encode(nonce + ciphertext).decode("ascii")


def decrypt_pii(value: str, *, field: str) -> str:
    payload = base64.urlsafe_b64decode(value.encode("ascii"))
    nonce, ciphertext = payload[:12], payload[12:]
    plaintext = AESGCM(settings.encryption_key).decrypt(
        nonce,
        ciphertext,
        field.encode("ascii"),
    )
    return plaintext.decode("utf-8")
