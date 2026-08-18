#!/usr/bin/env python3
"""Insurance Pool"""
import json, time, sqlite3

class Insurance:
    def __init__(self):
        self.db = sqlite3.connect("insurance.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS policies(
            id TEXT PRIMARY KEY, holder TEXT, coverage REAL,
            premium REAL, status TEXT, created_at REAL)""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS claims(
            id TEXT PRIMARY KEY, policy_id TEXT, amount REAL,
            status TEXT, filed_at REAL)""")
        self.db.commit()
    
    def create_policy(self, holder, coverage, premium):
        policy_id = hashlib.sha256(f"{holder}{coverage}{time.time()}".encode()).hexdigest()[:20]
        self.db.execute("INSERT INTO policies VALUES(?,?,?,?,?,?)",
                       (policy_id, holder, coverage, premium, 'active', time.time()))
        self.db.commit()
        return policy_id
    
    def get_status(self):
        return {
            'policies': self.db.execute("SELECT COUNT(*) FROM policies").fetchone()[0],
            'claims': self.db.execute("SELECT COUNT(*) FROM claims").fetchone()[0]
        }
