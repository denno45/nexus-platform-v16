#!/usr/bin/env python3
"""Multi-Signature Wallet"""
import json, time, hashlib, sqlite3

class MultiSig:
    def __init__(self):
        self.db = sqlite3.connect("multisig.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS wallets(
            id TEXT PRIMARY KEY, owners TEXT, required INTEGER,
            balance REAL, created_at REAL)""")
        self.db.commit()
    
    def create_wallet(self, owners, required):
        wallet_id = hashlib.sha256(f"{owners}{required}{time.time()}".encode()).hexdigest()[:20]
        self.db.execute("INSERT INTO wallets VALUES(?,?,?,0,?)",
                       (wallet_id, json.dumps(owners), required, time.time()))
        self.db.commit()
        return wallet_id
    
    def get_status(self):
        return {
            'wallets': self.db.execute("SELECT COUNT(*) FROM wallets").fetchone()[0],
            'total_balance': self.db.execute("SELECT SUM(balance) FROM wallets").fetchone()[0] or 0
        }
