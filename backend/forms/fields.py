import json
import base64
from django.db import models
from django.conf import settings
from cryptography.fernet import Fernet
from django.core.exceptions import ImproperlyConfigured

class EncryptedJSONField(models.TextField):
    """
    A JSONField that encrypts its content using Fernet (symmetric encryption).
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        key = getattr(settings, 'SECRET_KEY', None)
        if not key:
            raise ImproperlyConfigured("SECRET_KEY is required for encryption.")
        
        # Ensure key is 32 url-safe base64-encoded bytes
        # For simplicity in this prototype, we derive a 32-byte key from the SECRET_KEY
        # In production, use a dedicated FERNET_KEY setting.
        import hashlib
        key_bytes = hashlib.sha256(key.encode()).digest()
        self.fernet = Fernet(base64.urlsafe_b64encode(key_bytes))

    def get_prep_value(self, value):
        if value is None:
            return value
        json_data = json.dumps(value)
        encrypted_data = self.fernet.encrypt(json_data.encode('utf-8'))
        return encrypted_data.decode('utf-8')

    def from_db_value(self, value, expression, connection):
        if value is None:
            return value
        try:
            decrypted_data = self.fernet.decrypt(value.encode('utf-8'))
            return json.loads(decrypted_data.decode('utf-8'))
        except Exception:
            # In case of decryption error (e.g., key rotation issues or plain text data)
            # Fallback or re-raise. For now, let's assume it might be plain text if dev changed things.
             try:
                 return json.loads(value)
             except:
                 return {}
    
    def to_python(self, value):
        if isinstance(value, dict):
            return value
        if value is None:
            return value
        try:
            return json.loads(value)
        except:
            return value
