#!/usr/bin/env python3
"""Mining - Fixed"""

import json, time, hashlib, sqlite3

class Mining:
    def __init__(self):
        self.db = sqlite3.connect("mining.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS blocks(
            height INTEGER PRIMARY KEY, hash TEXT, prev_hash TEXT,
            data TEXT, nonce INTEGER, miner TEXT, timestamp REAL)""")
        
        count = self.db.execute("SELECT COUNT(*) FROM blocks").fetchone()[0]
        if count == 0:
            self._create_genesis()
    
    def _create_genesis(self):
        genesis_hash = hashlib.sha256(b'genesis_block').hexdigest()
        self.db.execute("""INSERT INTO blocks VALUES(0,?,?,'Genesis Block',0,'system',?)""",
                       (genesis_hash, '0'*64, time.time()))
        self.db.commit()
    
    def mine(self, data, miner="anonymous"):
        height = self.db.execute("SELECT MAX(height) FROM blocks").fetchone()[0] + 1
        prev = self.db.execute("SELECT hash FROM blocks WHERE height=?",
                               (height-1,)).fetchone()[0]
        
        nonce = 0
        start = time.time()
        while True:
            h = hashlib.sha256(f"{height}{prev}{data}{nonce}{miner}".encode()).hexdigest()
            if h.startswith("00"):
                break
            nonce += 1
        
        mining_time = time.time() - start
        
        self.db.execute("""INSERT INTO blocks VALUES(?,?,?,?,?,?,?)""",
                       (height, h, prev, data, nonce, miner, time.time()))
        self.db.commit()
        
        return {
            'height': height,
            'hash': h[:20],
            'nonce': nonce,
            'miner': miner[:15],
            'time_seconds': round(mining_time, 2)
        }
    
    def get_chain(self):
        rows = self.db.execute("SELECT * FROM blocks ORDER BY height").fetchall()
        return [{"height":r[0],"hash":r[1][:16],"data":r[3],"nonce":r[4]} for r in rows]
    
    def get_status(self):
        return {
            'height': self.db.execute("SELECT MAX(height) FROM blocks").fetchone()[0],
            'difficulty': '2 zeros',
            'total_blocks': self.db.execute("SELECT COUNT(*) FROM blocks").fetchone()[0]
        }

if __name__ == "__main__":
    m = Mining()
    print(json.dumps(m.get_status(), indent=2))
