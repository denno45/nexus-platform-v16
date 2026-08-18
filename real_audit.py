#!/usr/bin/env python3
"""REAL Audit Logging System"""
import json, time, sqlite3

class AuditLog:
    def __init__(self):
        self.db = sqlite3.connect("audit.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS audit_logs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actor TEXT, action TEXT, resource TEXT,
            details TEXT, timestamp REAL)""")
        self.db.commit()
    
    def log(self, actor, action, resource, details=""):
        """Record audit entry"""
        self.db.execute("""INSERT INTO audit_logs(actor,action,resource,details,timestamp)
                          VALUES(?,?,?,?,?)""",
                       (actor, action, resource, details, time.time()))
        self.db.commit()
        return True
    
    def get_logs(self, actor=None, limit=50):
        """Get audit logs"""
        if actor:
            logs = self.db.execute("SELECT * FROM audit_logs WHERE actor=? ORDER BY timestamp DESC LIMIT ?",
                                  (actor, limit)).fetchall()
        else:
            logs = self.db.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?",
                                  (limit,)).fetchall()
        
        return [{
            'actor': r[1], 'action': r[2], 'resource': r[3],
            'details': r[4], 'time': time.strftime('%H:%M:%S', time.localtime(r[5]))
        } for r in logs]
    
    def get_stats(self):
        return {
            'total_entries': self.db.execute("SELECT COUNT(*) FROM audit_logs").fetchone()[0],
            'unique_actors': self.db.execute("SELECT COUNT(DISTINCT actor) FROM audit_logs").fetchone()[0]
        }

if __name__ == "__main__":
    audit = AuditLog()
    
    print("=" * 50)
    print("📝 AUDIT LOG TEST")
    print("=" * 50)
    
    # Log events
    audit.log("alice", "login", "auth", "successful login")
    audit.log("alice", "transfer", "tokens", "sent 100 NXS to bob")
    audit.log("bob", "mine", "blockchain", "mined block #5")
    audit.log("admin", "revoke", "api_key", "revoked key for charlie")
    
    logs = audit.get_logs()
    print(f"✅ {len(logs)} audit entries recorded")
    
    for log in logs:
        print(f"  [{log['time']}] {log['actor']} - {log['action']} - {log['resource']}")
    
    print(f"\n📊 Stats: {audit.get_stats()}")
    print("=" * 50)
