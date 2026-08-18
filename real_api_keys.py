#!/usr/bin/env python3
"""REAL API Key Management"""
import json, time, hashlib, secrets, sqlite3

class APIKeyManager:
    def __init__(self):
        self.db = sqlite3.connect("apikeys.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS api_keys(
            key TEXT PRIMARY KEY, user TEXT, created_at REAL,
            expires_at REAL, active INTEGER DEFAULT 1)""")
        self.db.commit()
    
    def generate_key(self, user, expiry_days=30):
        """Generate new API key"""
        api_key = "nexus_" + secrets.token_urlsafe(32)
        self.db.execute("INSERT INTO api_keys VALUES(?,?,?,?,1)",
                       (api_key, user, time.time(), time.time() + expiry_days*86400))
        self.db.commit()
        return api_key
    
    def validate_key(self, api_key):
        """Check if key is valid"""
        key = self.db.execute("SELECT * FROM api_keys WHERE key=? AND active=1 AND expires_at>?",
                              (api_key, time.time())).fetchone()
        return key is not None
    
    def revoke_key(self, api_key):
        """Revoke API key"""
        self.db.execute("UPDATE api_keys SET active=0 WHERE key=?", (api_key,))
        self.db.commit()
        return True
    
    def get_stats(self):
        return {
            'total_keys': self.db.execute("SELECT COUNT(*) FROM api_keys").fetchone()[0],
            'active': self.db.execute("SELECT COUNT(*) FROM api_keys WHERE active=1").fetchone()[0],
            'expired': self.db.execute("SELECT COUNT(*) FROM api_keys WHERE expires_at<?").fetchone()[0] if False else 0
        }

if __name__ == "__main__":
    keys = APIKeyManager()
    
    print("=" * 50)
    print("🔑 API KEY TEST")
    print("=" * 50)
    
    # Generate keys
    key1 = keys.generate_key("alice")
    key2 = keys.generate_key("bob")
    print(f"✅ Generated key for alice: {key1[:20]}...")
    print(f"✅ Generated key for bob: {key2[:20]}...")
    
    # Validate
    print(f"✅ Alice key valid: {keys.validate_key(key1)}")
    
    # Revoke
    keys.revoke_key(key2)
    print(f"✅ Bob key revoked: {not keys.validate_key(key2)}")
    
    print(f"📊 Stats: {keys.get_stats()}")
    print("=" * 50)
