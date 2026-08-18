#!/usr/bin/env python3
"""
NEXUS DAO v1.0
Decentralized Autonomous Organization
"""

import json, time, hashlib, secrets, sqlite3

class DAO:
    def __init__(self):
        self.db = sqlite3.connect("dao.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS members(
            address TEXT PRIMARY KEY, tokens INTEGER, reputation REAL DEFAULT 50)""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS proposals(
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, description TEXT,
            proposer TEXT, created_at REAL, deadline REAL, status TEXT DEFAULT 'active')""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS votes(
            id INTEGER PRIMARY KEY AUTOINCREMENT, proposal_id INTEGER,
            voter TEXT, choice TEXT, weight INTEGER, voted_at REAL)""")
        self.db.commit()
    
    def join(self, address, tokens=100):
        self.db.execute("INSERT OR REPLACE INTO members VALUES(?,?,50)",
                       (address, tokens))
        self.db.commit()
        return True
    
    def propose(self, title, description, proposer):
        self.db.execute("""INSERT INTO proposals(title,description,proposer,created_at,deadline)
                          VALUES(?,?,?,?,?)""",
                       (title, description, proposer, time.time(), time.time()+604800))
        self.db.commit()
        return True
    
    def vote(self, proposal_id, voter, choice):
        member = self.db.execute("SELECT tokens FROM members WHERE address=?",
                                 (voter,)).fetchone()
        if member:
            self.db.execute("""INSERT INTO votes(proposal_id,voter,choice,weight,voted_at)
                              VALUES(?,?,?,?,?)""",
                          (proposal_id, voter, choice, member[0], time.time()))
            self.db.commit()
            return True
        return False
    
    def get_results(self, proposal_id):
        votes = self.db.execute("""SELECT choice,SUM(weight) FROM votes 
                                   WHERE proposal_id=? GROUP BY choice""",
                                (proposal_id,)).fetchall()
        results = {r[0]: r[1] for r in votes}
        total = sum(results.values())
        if total > 0:
            results['yes_percent'] = results.get('yes',0)/total*100
        return results
    
    def get_status(self):
        return {
            'members': self.db.execute("SELECT COUNT(*) FROM members").fetchone()[0],
            'proposals': self.db.execute("SELECT COUNT(*) FROM proposals").fetchone()[0],
            'votes': self.db.execute("SELECT COUNT(*) FROM votes").fetchone()[0]
        }

if __name__ == "__main__":
    dao = DAO()
    print("=" * 50)
    print("🏛️ DAO ACTIVE")
    print("=" * 50)
    print(json.dumps(dao.get_status(), indent=2))
