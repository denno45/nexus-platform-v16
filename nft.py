#!/usr/bin/env python3
"""NFT System"""
import json, time, hashlib, sqlite3

class NFT:
    def __init__(self):
        self.db = sqlite3.connect("nft.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS nfts(
            id TEXT PRIMARY KEY, name TEXT, creator TEXT,
            owner TEXT, price REAL, created_at REAL)""")
        self.db.commit()
    
    def mint(self, name, creator):
        nft_id = hashlib.sha256(f"{name}{creator}{time.time()}".encode()).hexdigest()[:20]
        self.db.execute("INSERT INTO nfts VALUES(?,?,?,?,?,?)",
                       (nft_id, name, creator, creator, 0, time.time()))
        self.db.commit()
        return nft_id
    
    def list_nft(self, nft_id, price):
        self.db.execute("UPDATE nfts SET price=? WHERE id=?", (price, nft_id))
        self.db.commit()
        return True
    
    def buy(self, nft_id, buyer):
        nft = self.db.execute("SELECT * FROM nfts WHERE id=?", (nft_id,)).fetchone()
        if nft:
            self.db.execute("UPDATE nfts SET owner=? WHERE id=?", (buyer, nft_id))
            self.db.commit()
            return True
        return False
    
    def get_status(self):
        return {
            'total_nfts': self.db.execute("SELECT COUNT(*) FROM nfts").fetchone()[0],
            'listed': self.db.execute("SELECT COUNT(*) FROM nfts WHERE price>0").fetchone()[0]
        }
