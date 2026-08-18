#!/usr/bin/env python3
"""Oracle System for external data"""
import json, time, random, sqlite3

class Oracle:
    def __init__(self):
        self.db = sqlite3.connect("oracle.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS data_feeds(
            id TEXT PRIMARY KEY, value REAL, updated_at REAL)""")
        
        # Initialize price feeds
        feeds = [
            ('nexus_usd', 0.10),
            ('btc_usd', 65000),
            ('eth_usd', 3500),
        ]
        for feed in feeds:
            self.db.execute("INSERT OR IGNORE INTO data_feeds VALUES(?,?,?)",
                          (feed[0], feed[1], time.time()))
        self.db.commit()
    
    def get_price(self, feed_id):
        r = self.db.execute("SELECT value FROM data_feeds WHERE id=?",
                           (feed_id,)).fetchone()
        return r[0] if r else 0
    
    def update_price(self, feed_id, value):
        self.db.execute("UPDATE data_feeds SET value=?, updated_at=? WHERE id=?",
                       (value, time.time(), feed_id))
        self.db.commit()
        return True
    
    def get_status(self):
        return {
            'feeds': self.db.execute("SELECT COUNT(*) FROM data_feeds").fetchone()[0],
            'nexus_price': self.get_price('nexus_usd')
        }
