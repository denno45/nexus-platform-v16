#!/usr/bin/env python3
"""Liquidity Pool AMM"""
import json, time, sqlite3

class Liquidity:
    def __init__(self):
        self.db = sqlite3.connect("liquidity.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS pools(
            id TEXT PRIMARY KEY, token_a TEXT, token_b TEXT,
            reserve_a REAL, reserve_b REAL, lp_tokens REAL)""")
        
        pools = [
            ('nexus_usdt', 'NEXUS', 'USDT', 1000000, 1000000, 0),
            ('nexus_eth', 'NEXUS', 'ETH', 1000000, 100, 0),
        ]
        for pool in pools:
            self.db.execute("INSERT OR IGNORE INTO pools VALUES(?,?,?,?,?,?)", pool)
        self.db.commit()
    
    def add_liquidity(self, pool_id, amount_a, amount_b):
        pool = self.db.execute("SELECT * FROM pools WHERE id=?", (pool_id,)).fetchone()
        if pool:
            lp = (amount_a * amount_b) ** 0.5
            self.db.execute("""UPDATE pools SET reserve_a=reserve_a+?, reserve_b=reserve_b+?,
                              lp_tokens=lp_tokens+? WHERE id=?""",
                          (amount_a, amount_b, lp, pool_id))
            self.db.commit()
            return lp
        return None
    
    def swap(self, pool_id, token_in, amount_in):
        pool = self.db.execute("SELECT * FROM pools WHERE id=?", (pool_id,)).fetchone()
        if pool:
            # AMM: x * y = k
            if token_in == pool[1]:
                amount_out = (amount_in * pool[4]) / (pool[3] + amount_in)
                self.db.execute("UPDATE pools SET reserve_a=reserve_a+?, reserve_b=reserve_b-? WHERE id=?",
                              (amount_in, amount_out, pool_id))
            else:
                amount_out = (amount_in * pool[3]) / (pool[4] + amount_in)
                self.db.execute("UPDATE pools SET reserve_a=reserve_a-?, reserve_b=reserve_b+? WHERE id=?",
                              (amount_out, amount_in, pool_id))
            self.db.commit()
            return amount_out
        return None
    
    def get_status(self):
        return {
            'pools': self.db.execute("SELECT COUNT(*) FROM pools").fetchone()[0],
            'total_liquidity': self.db.execute("SELECT SUM(reserve_a+reserve_b) FROM pools").fetchone()[0] or 0
        }
