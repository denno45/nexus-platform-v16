#!/usr/bin/env python3
"""REAL Authentication with sessions"""
import hashlib, secrets, time, json, sqlite3

class RealAuth:
    def __init__(self):
        self.db = sqlite3.connect("auth.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY,
            password_hash TEXT,
            salt TEXT,
            created_at REAL)""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS sessions(
            token TEXT PRIMARY KEY,
            username TEXT,
            created_at REAL,
            expires_at REAL)""")
        self.db.commit()
    
    def register(self, username, password):
        """Register with salted hash"""
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256(
            (salt + password).encode()
        ).hexdigest()
        
        try:
            self.db.execute("INSERT INTO users VALUES(?,?,?,?)",
                          (username, password_hash, salt, time.time()))
            self.db.commit()
            return True
        except:
            return False
    
    def login(self, username, password):
        """Login and create session"""
        user = self.db.execute("SELECT * FROM users WHERE username=?",
                               (username,)).fetchone()
        if not user:
            return None
        
        salt = user[2]
        expected_hash = hashlib.sha256((salt + password).encode()).hexdigest()
        
        if expected_hash != user[1]:
            return None
        
        token = secrets.token_urlsafe(32)
        self.db.execute("INSERT INTO sessions VALUES(?,?,?,?)",
                       (token, username, time.time(), time.time() + 3600))
        self.db.commit()
        return token
    
    def validate_session(self, token):
        """Check if session valid"""
        session = self.db.execute("SELECT * FROM sessions WHERE token=? AND expires_at>?",
                                  (token, time.time())).fetchone()
        return session is not None

if __name__ == "__main__":
    auth = RealAuth()
    
    print("=" * 50)
    print("🔐 REAL AUTH TEST")
    print("=" * 50)
    
    # Register
    auth.register("alice", "password123")
    print("✅ User registered")
    
    # Login
    token = auth.login("alice", "password123")
    print(f"✅ Login token: {token[:20]}...")
    
    # Validate
    valid = auth.validate_session(token)
    print(f"✅ Session valid: {valid}")
    
    # Wrong password
    wrong = auth.login("alice", "wrong")
    print(f"❌ Wrong password: {wrong is None}")
    print("=" * 50)
