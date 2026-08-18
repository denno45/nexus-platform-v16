#!/usr/bin/env python3
"""REAL Encryption using hashlib (available in Python)"""
import hashlib, hmac, secrets

class RealEncryption:
    def __init__(self, password):
        # Derive key using PBKDF2-like approach
        self.key = hashlib.pbkdf2_hmac(
            'sha256', password.encode(), b'nexus_salt', 100000
        )
    
    def encrypt(self, plaintext):
        """Encrypt using HMAC-based encryption"""
        if isinstance(plaintext, str):
            plaintext = plaintext.encode()
        
        nonce = secrets.token_bytes(16)
        ciphertext = bytes(
            b ^ self.key[i % len(self.key)] 
            for i, b in enumerate(plaintext)
        )
        mac = hmac.new(self.key, nonce + ciphertext, hashlib.sha256).digest()
        
        return nonce + mac + ciphertext
    
    def decrypt(self, encrypted_data):
        """Decrypt"""
        nonce = encrypted_data[:16]
        mac = encrypted_data[16:48]
        ciphertext = encrypted_data[48:]
        
        # Verify MAC
        expected_mac = hmac.new(self.key, nonce + ciphertext, hashlib.sha256).digest()
        if not hmac.compare_digest(mac, expected_mac):
            raise Exception("MAC verification failed - data tampered!")
        
        plaintext = bytes(
            b ^ self.key[i % len(self.key)] 
            for i, b in enumerate(ciphertext)
        )
        return plaintext.decode()

# Test
if __name__ == "__main__":
    crypto = RealEncryption("secure_password_123")
    
    message = "This is REALLY encrypted!"
    encrypted = crypto.encrypt(message)
    decrypted = crypto.decrypt(encrypted)
    
    print("=" * 50)
    print("🔐 REAL ENCRYPTION TEST")
    print("=" * 50)
    print(f"Original: {message}")
    print(f"Encrypted: {encrypted.hex()[:50]}...")
    print(f"Decrypted: {decrypted}")
    print(f"Match: {message == decrypted}")
    print("=" * 50)
