#!/usr/bin/env python3
"""Escrow System"""
import json, time, hashlib, sqlite3

class Escrow:
    def __init__(self):
        self.db = sqlite3.connect("escrow.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS escrows(
            id TEXT PRIMARY KEY, buyer TEXT, seller TEXT,
            amount REAL, status TEXT, created_at REAL)""")
        self.db.commit()
    
    def create(self, buyer, seller, amount):
        escrow_id = hashlib.sha256(f"{buyer}{seller}{amount}{time.time()}".encode()).hexdigest()[:20]
        self.db.execute("INSERT INTO escrows VALUES(?,?,?,?,?,?)",
                       (escrow_id, buyer, seller, amount, 'pending', time.time()))
        self.db.commit()
        return escrow_id
    
    def release(self, escrow_id):
        self.db.execute("UPDATE escrows SET status='released' WHERE id=?", (escrow_id,))
        self.db.commit()
        return True
    
    def refund(self, escrow_id):
        self.db.execute("UPDATE escrows SET status='refunded' WHERE id=?", (escrow_id,))
        self.db.commit()
        return True
    
    def get_status(self):
        return {
            'total': self.db.execute("SELECT COUNT(*) FROM escrows").fetchone()[0],
            'pending': self.db.execute("SELECT COUNT(*) FROM escrows WHERE status='pending'").fetchone()[0],
            'released': self.db.execute("SELECT COUNT(*) FROM escrows WHERE status='released'").fetchone()[0]
        }
