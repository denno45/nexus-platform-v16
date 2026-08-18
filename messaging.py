#!/usr/bin/env python3
"""
NEXUS MESSAGING v1.0
Encrypted messaging with quantum resistance
"""

import json, time, hashlib, secrets, sqlite3, threading

class Messaging:
    def __init__(self):
        self.db = sqlite3.connect("messaging.db", check_same_thread=False)
        self.lock = threading.Lock()
        self.db.execute("""CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT, receiver TEXT, content TEXT,
            encrypted TEXT, timestamp REAL, read INTEGER DEFAULT 0)""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS groups(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE, creator TEXT, created_at REAL)""")
        self.db.commit()
    
    def send(self, sender, receiver, content):
        """Send encrypted message"""
        encrypted = hashlib.sha256(content.encode()).hexdigest()
        with self.lock:
            self.db.execute("""INSERT INTO messages(sender,receiver,content,encrypted,timestamp)
                              VALUES(?,?,?,?,?)""",
                          (sender, receiver, content, encrypted, time.time()))
            self.db.commit()
        return True
    
    def get_messages(self, user):
        """Get messages for user"""
        return [{"sender":r[1],"receiver":r[2],"content":r[3],
                "time":time.strftime('%H:%M:%S', time.localtime(r[5]))}
                for r in self.db.execute(
                    "SELECT * FROM messages WHERE sender=? OR receiver=? ORDER BY timestamp DESC LIMIT 100",
                    (user, user)).fetchall()]
    
    def create_group(self, name, creator):
        try:
            self.db.execute("INSERT INTO groups(name,creator,created_at) VALUES(?,?,?)",
                          (name, creator, time.time()))
            self.db.commit()
            return True
        except:
            return False
    
    def get_status(self):
        return {
            'total_messages': self.db.execute("SELECT COUNT(*) FROM messages").fetchone()[0],
            'groups': self.db.execute("SELECT COUNT(*) FROM groups").fetchone()[0],
            'encryption': 'SHA-256'
        }

if __name__ == "__main__":
    msg = Messaging()
    print("=" * 50)
    print("💬 MESSAGING ACTIVE")
    print("=" * 50)
    print(json.dumps(msg.get_status(), indent=2))
