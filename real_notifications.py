#!/usr/bin/env python3
"""REAL Notification System"""
import json, time, sqlite3, threading

class NotificationSystem:
    def __init__(self):
        self.db = sqlite3.connect("notifications.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS notifications(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT, title TEXT, message TEXT,
            type TEXT, read INTEGER DEFAULT 0,
            created_at REAL)""")
        self.db.commit()
    
    def notify(self, user, title, message, notif_type="info"):
        """Send notification"""
        self.db.execute("""INSERT INTO notifications(user,title,message,type,created_at)
                          VALUES(?,?,?,?,?)""",
                       (user, title, message, notif_type, time.time()))
        self.db.commit()
        return True
    
    def get_notifications(self, user, unread_only=False):
        """Get user notifications"""
        if unread_only:
            notifs = self.db.execute("""SELECT * FROM notifications WHERE user=? AND read=0
                                       ORDER BY created_at DESC""",
                                    (user,)).fetchall()
        else:
            notifs = self.db.execute("""SELECT * FROM notifications WHERE user=?
                                       ORDER BY created_at DESC LIMIT 50""",
                                    (user,)).fetchall()
        
        return [{
            'id': r[0], 'title': r[2], 'message': r[3],
            'type': r[4], 'read': bool(r[5])
        } for r in notifs]
    
    def mark_read(self, notification_id):
        self.db.execute("UPDATE notifications SET read=1 WHERE id=?",
                       (notification_id,))
        self.db.commit()
    
    def get_stats(self):
        return {
            'total': self.db.execute("SELECT COUNT(*) FROM notifications").fetchone()[0],
            'unread': self.db.execute("SELECT COUNT(*) FROM notifications WHERE read=0").fetchone()[0]
        }

if __name__ == "__main__":
    ns = NotificationSystem()
    
    print("=" * 50)
    print("🔔 NOTIFICATION TEST")
    print("=" * 50)
    
    ns.notify("alice", "Welcome", "Welcome to Nexus!", "welcome")
    ns.notify("alice", "Payment", "You received 100 NXS", "payment")
    ns.notify("alice", "Alert", "New proposal created", "dao")
    
    notifs = ns.get_notifications("alice")
    print(f"✅ {len(notifs)} notifications sent")
    
    stats = ns.get_stats()
    print(f"📊 Stats: {stats}")
    print("=" * 50)
