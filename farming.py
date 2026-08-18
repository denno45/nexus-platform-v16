#!/usr/bin/env python3
"""Yield Farming System"""
import json, time, sqlite3

class Farming:
    def __init__(self):
        self.db = sqlite3.connect("farming.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS farms(
            id INTEGER PRIMARY KEY AUTOINCREMENT, farmer TEXT,
            pool TEXT, amount REAL, apy REAL, started_at REAL, rewards REAL)""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS pools(
            id TEXT PRIMARY KEY, name TEXT, total_locked REAL, apy REAL)""")
        
        # Initialize pools
        pools = [
            ('nexus_usdt', 'NEXUS-USDT', 0, 25.0),
            ('nexus_eth', 'NEXUS-ETH', 0, 35.0),
            ('nexus_bnb', 'NEXUS-BNB', 0, 30.0),
        ]
        for pool in pools:
            self.db.execute("INSERT OR IGNORE INTO pools VALUES(?,?,?,?)", pool)
        self.db.commit()
    
    def stake(self, farmer, pool, amount):
        apy = self.db.execute("SELECT apy FROM pools WHERE id=?", (pool,)).fetchone()[0]
        self.db.execute("""INSERT INTO farms(farmer,pool,amount,apy,started_at,rewards)
                          VALUES(?,?,?,?,?,0)""",
                       (farmer, pool, amount, apy, time.time()))
        self.db.execute("UPDATE pools SET total_locked=total_locked+? WHERE id=?", (amount, pool))
        self.db.commit()
        return True
    
    def get_pools(self):
        return [{"id":r[0],"name":r[1],"locked":r[2],"apy":r[3]}
                for r in self.db.execute("SELECT * FROM pools")]
    
    def get_status(self):
        return {
            'pools': len(self.get_pools()),
            'total_staked': self.db.execute("SELECT SUM(amount) FROM farms").fetchone()[0] or 0,
            'farmers': self.db.execute("SELECT COUNT(DISTINCT farmer) FROM farms").fetchone()[0]
        }
