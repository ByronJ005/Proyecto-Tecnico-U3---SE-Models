"""
Módulo de seguridad para cifrado AES-256-GCM
Proporciona cifrado/descifrado de datos sensibles
"""
import os
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from django.conf import settings


class AES256GCMCipher:
    """Clase para cifrado/descifrado usando AES-256-GCM"""
    
    # Parámetros de PBKDF2HMAC
    ITERATIONS = 100000
    SALT_LENGTH = 16
    NONCE_LENGTH = 12
    
    @staticmethod
    def _derive_key(password: str, salt: bytes) -> bytes:
        """
        Derivar una clave de 256 bits desde una contraseña usando PBKDF2HMAC
        
        Args:
            password: Contraseña o string master
            salt: Salt de 16 bytes
            
        Returns:
            Clave de 32 bytes (256 bits)
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,  # 256 bits
            salt=salt,
            iterations=AES256GCMCipher.ITERATIONS,
        )
        return kdf.derive(password.encode())
    
    @staticmethod
    def encrypt(plaintext: str, master_key: str = None) -> str:
        """
        Cifrar un string usando AES-256-GCM
        
        Args:
            plaintext: Texto a cifrar
            master_key: Clave maestra (si es None, usa settings.SECRET_KEY)
            
        Returns:
            String cifrado en formato base64: salt + nonce + ciphertext + tag
        """
        if master_key is None:
            master_key = settings.SECRET_KEY[:32]  # Usar parte de SECRET_KEY
        
        # Generar salt y nonce aleatorios
        salt = os.urandom(AES256GCMCipher.SALT_LENGTH)
        nonce = os.urandom(AES256GCMCipher.NONCE_LENGTH)
        
        # Derivar clave de 256 bits
        key = AES256GCMCipher._derive_key(master_key, salt)
        
        # Cifrar con AES-256-GCM
        cipher = AESGCM(key)
        ciphertext = cipher.encrypt(nonce, plaintext.encode(), None)
        
        # Combinar: salt (16) + nonce (12) + ciphertext+tag (16+)
        # El ciphertext incluye el authentication tag de 16 bytes
        encrypted_data = salt + nonce + ciphertext
        
        # Convertir a base64 para almacenar/transmitir
        return base64.b64encode(encrypted_data).decode('utf-8')
    
    @staticmethod
    def decrypt(encrypted_str: str, master_key: str = None) -> str:
        """
        Descifrar un string cifrado con AES-256-GCM
        
        Args:
            encrypted_str: String cifrado en formato base64
            master_key: Clave maestra (si es None, usa settings.SECRET_KEY)
            
        Returns:
            Texto descifrado
            
        Raises:
            ValueError: Si el descifrado falla (datos corrupto o clave incorrecta)
        """
        if master_key is None:
            master_key = settings.SECRET_KEY[:32]
        
        try:
            # Decodificar de base64
            encrypted_data = base64.b64decode(encrypted_str.encode('utf-8'))
            
            # Extraer componentes
            salt = encrypted_data[:AES256GCMCipher.SALT_LENGTH]
            nonce = encrypted_data[AES256GCMCipher.SALT_LENGTH:
                                   AES256GCMCipher.SALT_LENGTH + AES256GCMCipher.NONCE_LENGTH]
            ciphertext = encrypted_data[AES256GCMCipher.SALT_LENGTH + AES256GCMCipher.NONCE_LENGTH:]
            
            # Derivar clave
            key = AES256GCMCipher._derive_key(master_key, salt)
            
            # Descifrar
            cipher = AESGCM(key)
            plaintext = cipher.decrypt(nonce, ciphertext, None)
            
            return plaintext.decode('utf-8')
        
        except Exception as e:
            raise ValueError(f"Error al descifrar: {str(e)}")
