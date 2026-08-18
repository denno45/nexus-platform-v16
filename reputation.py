#!/usr/bin/env python3
"""Reputation System"""
import json, time, sqlite3

class Reputation:
    def __init__(self):
        self.db = sqlite3.connect("reputation.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS scores(
            address TEXT PRIMARY KEY, score REAL, interactions INTEGER,
            last_updated REAL)""")
        self.db.commit()
    
    def rate(self, address, rating):
        current = self.db.execute("SELECT score, interactions FROM scores WHERE address=?",
                                  (address,)).fetchone()
        if current:
            new_score = (current[0] * current[1] + rating) / (current[1] + 1)
            self.db.execute("UPDATE scores SET score=?, interactions=interactions+1, last_updated=? WHERE address=?",
                          (new_score, time.time(), address))
        else:
            self.db.execute("INSERT INTO scores VALUES(?,?,1,?)",
                          (address, rating, time.time()))
        self.db.commit()
        return True
    
    def get_score(self, address):
        r = self.db.execute("SELECT score FROM scores WHERE address=?", (address,)).fetchone()
        return r[0] if r else 50.0
    
    def get_status(self):
        return {
            'tracked': self.db.execute("SELECT COUNT(*) FROM scores").fetchone()[0],
            'avg_score': self.db.execute("SELECT AVG(score) FROM scores").fetchone()[0] or 50
        }
