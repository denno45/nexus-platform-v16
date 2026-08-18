#!/usr/bin/env python3
"""Token System for Nexus Ultimate"""
import json, time, hashlib, sqlite3

class TokenSystem:
    def __init__(self):
        self.db = sqlite3.connect("tokens.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS accounts(
            address TEXT PRIMARY KEY, balance REAL)""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS transfers(
            hash TEXT PRIMARY KEY, sender TEXT, receiver TEXT,
            amount REAL, timestamp REAL)""")
        if self.db.execute("SELECT COUNT(*) FROM accounts").fetchone()[0] == 0:
            self.db.execute("INSERT INTO accounts VALUES('genesis',1000000000)")
            self.db.commit()
    
    def transfer(self, sender, receiver, amount):
        bal = self.db.execute("SELECT balance FROM accounts WHERE address=?",
                              (sender,)).fetchone()
        if not bal or bal[0] < amount:
            return None
        tx = hashlib.sha256(f"{sender}{receiver}{amount}{time.time()}".encode()).hexdigest()
        self.db.execute("UPDATE accounts SET balance=balance-? WHERE address=?", (amount, sender))
        self.db.execute("""INSERT INTO accounts VALUES(?,?)
                          ON CONFLICT(address) DO UPDATE SET balance=balance+?""",
                       (receiver, amount, amount))
        self.db.execute("INSERT INTO transfers VALUES(?,?,?,?,?)",
                       (tx, sender, receiver, amount, time.time()))
        self.db.commit()
        return tx
    
    def balance(self, address):
        r = self.db.execute("SELECT balance FROM accounts WHERE address=?",
                           (address,)).fetchone()
        return r[0] if r else 0
    
    def get_status(self):
        return {
            'total_supply': 1000000000,
            'accounts': self.db.execute("SELECT COUNT(*) FROM accounts").fetchone()[0],
            'transfers': self.db.execute("SELECT COUNT(*) FROM transfers").fetchone()[0]
        }
