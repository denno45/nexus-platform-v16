#!/usr/bin/env python3
"""Prediction Market"""
import json, time, sqlite3

class Prediction:
    def __init__(self):
        self.db = sqlite3.connect("prediction.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS markets(
            id TEXT PRIMARY KEY, question TEXT, yes_price REAL,
            no_price REAL, resolved TEXT, created_at REAL)""")
        self.db.commit()
    
    def create_market(self, question):
        market_id = hashlib.sha256(f"{question}{time.time()}".encode()).hexdigest()[:20]
        self.db.execute("INSERT INTO markets VALUES(?,?,0.5,0.5,NULL,?)",
                       (market_id, question, time.time()))
        self.db.commit()
        return market_id
    
    def get_status(self):
        return {
            'markets': self.db.execute("SELECT COUNT(*) FROM markets").fetchone()[0],
            'resolved': self.db.execute("SELECT COUNT(*) FROM markets WHERE resolved IS NOT NULL").fetchone()[0]
        }
