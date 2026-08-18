#!/usr/bin/env python3
"""REAL Token System with actual balance tracking"""
import sqlite3, hashlib, time

class RealTokens:
    def __init__(self):
        self.db = sqlite3.connect("real_tokens.db")
        self.db.execute("""CREATE TABLE IF NOT EXISTS balances(
            address TEXT PRIMARY KEY, balance REAL CHECK(balance >= 0))""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS transfers(
            hash TEXT PRIMARY KEY, sender TEXT, receiver TEXT,
            amount REAL, timestamp REAL)""")
        self.db.commit()
        
        # Initialize with genesis
        if self.db.execute("SELECT COUNT(*) FROM balances").fetchone()[0] == 0:
            self.db.execute("INSERT INTO balances VALUES('genesis', 1000000000)")
            self.db.commit()
    
    def transfer(self, sender, receiver, amount):
        """REAL transfer with validation"""
        if amount <= 0:
            return False, "Amount must be positive"
        
        if sender == receiver:
            return False, "Cannot send to yourself"
        
        sender_balance = self.get_balance(sender)
        if sender_balance < amount:
            return False, "Insufficient balance"
        
        # Atomic transaction
        try:
            self.db.execute("BEGIN")
            self.db.execute("UPDATE balances SET balance = balance - ? WHERE address = ?",
                          (amount, sender))
            self.db.execute("""INSERT INTO balances(address, balance) VALUES(?, ?)
                              ON CONFLICT(address) DO UPDATE SET balance = balance + ?""",
                          (receiver, amount, amount))
            
            tx_hash = hashlib.sha256(
                f"{sender}{receiver}{amount}{time.time()}".encode()
            ).hexdigest()
            
            self.db.execute("INSERT INTO transfers VALUES(?, ?, ?, ?, ?)",
                          (tx_hash, sender, receiver, amount, time.time()))
            self.db.commit()
            return True, tx_hash
        except Exception as e:
            self.db.execute("ROLLBACK")
            return False, str(e)
    
    def get_balance(self, address):
        result = self.db.execute("SELECT balance FROM balances WHERE address = ?",
                                (address,)).fetchone()
        return result[0] if result else 0

if __name__ == "__main__":
    tokens = RealTokens()
    
    print("=" * 50)
    print("💰 REAL TOKEN TEST")
    print("=" * 50)
    print(f"Genesis balance: {tokens.get_balance('genesis'):,}")
    
    # Real transfer
    success, result = tokens.transfer("genesis", "alice", 500)
    if success:
        print(f"✅ Transfer successful: {result[:20]}...")
        print(f"Alice balance: {tokens.get_balance('alice')}")
        print(f"Genesis balance: {tokens.get_balance('genesis'):,}")
    
    # Failed transfer
    success, result = tokens.transfer("bob", "alice", 100)
    print(f"❌ Transfer failed: {result}")
    print("=" * 50)
