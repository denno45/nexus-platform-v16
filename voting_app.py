#!/usr/bin/env python3
"""REAL Voting Application"""
import json, time, hashlib, sqlite3

class VotingApp:
    def __init__(self):
        self.db = sqlite3.connect("voting_app.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS polls(
            id TEXT PRIMARY KEY, question TEXT, creator TEXT,
            created_at REAL, active INTEGER DEFAULT 1)""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS votes(
            id TEXT PRIMARY KEY, poll_id TEXT, voter TEXT,
            choice TEXT, voted_at REAL)""")
        self.db.commit()
    
    def create_poll(self, question, creator):
        poll_id = hashlib.sha256(f"{question}{creator}{time.time()}".encode()).hexdigest()[:12]
        self.db.execute("INSERT INTO polls VALUES(?,?,?,?,1)",
                       (poll_id, question, creator, time.time()))
        self.db.commit()
        return poll_id
    
    def vote(self, poll_id, voter, choice):
        vote_id = hashlib.sha256(f"{poll_id}{voter}{time.time()}".encode()).hexdigest()[:12]
        self.db.execute("INSERT INTO votes VALUES(?,?,?,?,?)",
                       (vote_id, poll_id, voter, choice, time.time()))
        self.db.commit()
        return True
    
    def get_results(self, poll_id):
        votes = self.db.execute("SELECT choice, COUNT(*) FROM votes WHERE poll_id=? GROUP BY choice",
                               (poll_id,)).fetchall()
        total = sum(v[1] for v in votes)
        results = {v[0]: v[1] for v in votes}
        results['total'] = total
        return results

if __name__ == "__main__":
    app = VotingApp()
    
    print("=" * 50)
    print("🗳️ NEXUS VOTING APP")
    print("=" * 50)
    
    poll = app.create_poll("Should Nexus launch mainnet?", "founder")
    print(f"\nPoll created: {poll}")
    print("Question: Should Nexus launch mainnet?")
    
    # Votes
    app.vote(poll, "user1", "yes")
    app.vote(poll, "user2", "yes")
    app.vote(poll, "user3", "no")
    
    results = app.get_results(poll)
    print(f"\nResults: {results}")
    print(f"Yes: {results.get('yes',0)} ({results.get('yes',0)/results['total']*100:.0f}%)")
    print(f"No: {results.get('no',0)} ({results.get('no',0)/results['total']*100:.0f}%)")
    print("=" * 50)
