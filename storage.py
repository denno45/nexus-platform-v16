#!/usr/bin/env python3
"""Encrypted Storage"""
import json, time, hashlib, sqlite3, secrets, zlib
from pathlib import Path

class Storage:
    def __init__(self):
        self.path = Path("storage")
        self.path.mkdir(exist_ok=True)
        self.key = hashlib.sha256(secrets.token_bytes(32)).digest()
        self.db = sqlite3.connect("storage.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS files(
            hash TEXT PRIMARY KEY, name TEXT, size INTEGER, created_at REAL)""")
        self.db.commit()
    
    def store(self, data, name):
        file_hash = hashlib.sha256(data).hexdigest()
        compressed = zlib.compress(data)
        encrypted = bytes(b ^ self.key[i % len(self.key)] for i, b in enumerate(compressed))
        (self.path / file_hash).write_bytes(encrypted)
        self.db.execute("INSERT INTO files VALUES(?,?,?,?)",
                       (file_hash, name, len(data), time.time()))
        self.db.commit()
        return file_hash
    
    def retrieve(self, file_hash):
        path = self.path / file_hash
        if not path.exists():
            return None
        encrypted = path.read_bytes()
        compressed = bytes(b ^ self.key[i % len(self.key)] for i, b in enumerate(encrypted))
        return zlib.decompress(compressed)
    
    def get_status(self):
        return {
            'files': self.db.execute("SELECT COUNT(*) FROM files").fetchone()[0],
            'encrypted': True,
            'path': str(self.path)
        }
