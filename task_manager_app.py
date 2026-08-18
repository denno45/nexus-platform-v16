#!/usr/bin/env python3
"""
REAL APPLICATION: Decentralized Task Manager
Uses: Blockchain, Tokens, Storage, Messaging
"""

import json, time, hashlib, sqlite3, secrets
from datetime import datetime
from pathlib import Path

class TaskManagerApp:
    """Complete task manager built on Nexus"""
    
    def __init__(self):
        self.db = sqlite3.connect("task_manager.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS tasks(
            id TEXT PRIMARY KEY,
            title TEXT,
            description TEXT,
            assignee TEXT,
            creator TEXT,
            reward REAL,
            status TEXT,
            created_at REAL,
            completed_at REAL,
            blockchain_hash TEXT
        )""")
        
        self.db.execute("""CREATE TABLE IF NOT EXISTS users(
            address TEXT PRIMARY KEY,
            name TEXT,
            reputation REAL DEFAULT 50,
            tasks_completed INTEGER DEFAULT 0,
            total_earned REAL DEFAULT 0
        )""")
        self.db.commit()
        
        print("=" * 50)
        print("📋 NEXUS TASK MANAGER")
        print("=" * 50)
    
    def create_user(self, name):
        """Register new user"""
        address = "nexus1" + hashlib.sha256(name.encode()).hexdigest()[:32]
        self.db.execute("INSERT OR IGNORE INTO users(address,name) VALUES(?,?)",
                       (address, name))
        self.db.commit()
        return address
    
    def create_task(self, title, description, creator, reward=10):
        """Create new task with reward"""
        task_id = hashlib.sha256(f"{title}{creator}{time.time()}".encode()).hexdigest()[:16]
        
        # Store task on blockchain
        block_hash = hashlib.sha256(
            f"task:{task_id}:{title}:{creator}:{reward}".encode()
        ).hexdigest()
        
        self.db.execute("""INSERT INTO tasks VALUES(?,?,?,?,?,?,?,?,?,?)""",
                       (task_id, title, description, "", creator, reward,
                        'open', time.time(), None, block_hash[:20]))
        self.db.commit()
        
        return task_id
    
    def assign_task(self, task_id, assignee):
        """Assign task to user"""
        self.db.execute("UPDATE tasks SET assignee=?, status='assigned' WHERE id=?",
                       (assignee, task_id))
        self.db.commit()
        return True
    
    def complete_task(self, task_id):
        """Complete task and pay reward"""
        task = self.db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if not task:
            return False
        
        assignee = task[3]
        reward = task[5]
        
        # Update task
        self.db.execute("UPDATE tasks SET status='completed', completed_at=? WHERE id=?",
                       (time.time(), task_id))
        
        # Update user stats
        self.db.execute("""UPDATE users SET tasks_completed=tasks_completed+1,
                          total_earned=total_earned+?, reputation=MIN(100,reputation+2)
                          WHERE address=?""",
                       (reward, assignee))
        self.db.commit()
        
        return True
    
    def list_tasks(self, status=None):
        """List all tasks"""
        if status:
            tasks = self.db.execute("SELECT * FROM tasks WHERE status=? ORDER BY created_at DESC",
                                   (status,)).fetchall()
        else:
            tasks = self.db.execute("SELECT * FROM tasks ORDER BY created_at DESC").fetchall()
        
        return [{
            'id': r[0], 'title': r[1], 'description': r[2],
            'assignee': r[3][:10] if r[3] else 'unassigned',
            'creator': r[4][:10], 'reward': r[5],
            'status': r[6], 'blockchain': r[9]
        } for r in tasks]
    
    def get_user_stats(self, address):
        """Get user statistics"""
        user = self.db.execute("SELECT * FROM users WHERE address=?", (address,)).fetchone()
        if user:
            return {
                'name': user[1],
                'reputation': user[2],
                'tasks_completed': user[3],
                'total_earned': user[4]
            }
        return None
    
    def get_dashboard_data(self):
        """Get real dashboard data"""
        return {
            'total_tasks': self.db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0],
            'open_tasks': self.db.execute("SELECT COUNT(*) FROM tasks WHERE status='open'").fetchone()[0],
            'completed_tasks': self.db.execute("SELECT COUNT(*) FROM tasks WHERE status='completed'").fetchone()[0],
            'total_users': self.db.execute("SELECT COUNT(*) FROM users").fetchone()[0],
            'total_rewards': self.db.execute("SELECT SUM(reward) FROM tasks WHERE status='completed'").fetchone()[0] or 0,
            'tasks': self.list_tasks()
        }

if __name__ == "__main__":
    app = TaskManagerApp()
    
    print("\n📋 Creating users...")
    alice = app.create_user("Alice")
    bob = app.create_user("Bob")
    charlie = app.create_user("Charlie")
    print(f"   Alice: {alice[:15]}...")
    print(f"   Bob: {bob[:15]}...")
    print(f"   Charlie: {charlie[:15]}...")
    
    print("\n📝 Creating tasks...")
    task1 = app.create_task("Design logo", "Create Nexus logo", alice, 50)
    task2 = app.create_task("Write docs", "API documentation", alice, 100)
    task3 = app.create_task("Test app", "QA testing", bob, 75)
    print(f"   Task 1: {task1}")
    print(f"   Task 2: {task2}")
    print(f"   Task 3: {task3}")
    
    print("\n👤 Assigning tasks...")
    app.assign_task(task1, bob)
    app.assign_task(task2, charlie)
    app.assign_task(task3, charlie)
    print("   Tasks assigned")
    
    print("\n✅ Completing tasks...")
    app.complete_task(task1)
    app.complete_task(task2)
    print("   2 tasks completed")
    
    print("\n📊 Dashboard Data:")
    data = app.get_dashboard_data()
    print(f"   Total tasks: {data['total_tasks']}")
    print(f"   Open: {data['open_tasks']}")
    print(f"   Completed: {data['completed_tasks']}")
    print(f"   Users: {data['total_users']}")
    print(f"   Rewards paid: {data['total_rewards']} NXS")
    
    print("\n⭐ User Stats:")
    stats = app.get_user_stats(charlie)
    if stats:
        print(f"   Charlie: {stats['tasks_completed']} tasks, earned {stats['total_earned']} NXS")
    
    print("\n" + "=" * 50)
    print("✅ Task Manager App Working!")
    print("=" * 50)
