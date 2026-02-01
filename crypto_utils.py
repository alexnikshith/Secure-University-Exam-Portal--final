from cryptography.fernet import Fernet
import base64
import hmac
import hashlib

# 🔑 FIXED KEY (generate ONCE and reuse)
# You can generate once using: Fernet.generate_key()
# and paste it here
KEY = b'9b6Y1xH6cJ7W2p8NqvF7d3o5cM0XrZ8K4tZb0V9Hk_s='

cipher = Fernet(KEY)
#encryption
def encrypt_and_encode(data: str) -> str:
    """
    Encrypts data using AES (Fernet) and encodes it for DB storage
    """
    encrypted = cipher.encrypt(data.encode())
    return base64.b64encode(encrypted).decode()
#decryption
def decode_and_decrypt(data: str) -> str:
    """
    Decodes and decrypts data back to original form
    """
    decrypted = cipher.decrypt(base64.b64decode(data.encode()))
    return decrypted.decode()


#encoding
def encode_data(data: str) -> str:
    """Encoding for safe storage/transport (not security)"""
    return base64.b64encode(data.encode()).decode()
#decoding
def decode_data(data: str) -> str:
    """Decoding encoded data"""
    return base64.b64decode(data.encode()).decode()


# 🖋️ DIGITAL SIGNATURES (HMAC)
def generate_signature(data: str) -> str:
    """
    Generates a hash-based digital signature (HMAC-SHA256)
    Ensures Data Authenticity and Integrity
    """
    signature = hmac.new(KEY, data.encode(), hashlib.sha256).digest()
    return base64.b64encode(signature).decode()

def verify_signature(data: str, signature_to_check: str) -> bool:
    """
    Verifies the integrity and authenticity of data using its signature
    Returns True if valid, False if tampered with
    """
    try:
        expected_signature = generate_signature(data)
        return hmac.compare_digest(expected_signature, signature_to_check)
    except Exception:
        return False