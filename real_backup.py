#!/usr/bin/env python3
"""REAL Backup & Restore System"""
import json, time, shutil, sqlite3, os
from pathlib import Path
from datetime import datetime

class BackupSystem:
    def __init__(self, backup_dir="backups"):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
        self.db = sqlite3.connect("backup_meta.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS backups(
            id TEXT PRIMARY KEY, created_at REAL, files INTEGER,
            size_bytes INTEGER, status TEXT)""")
        self.db.commit()
    
    def create_backup(self):
        """Create backup of all .db files"""
        backup_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = self.backup_dir / backup_id
        backup_path.mkdir(exist_ok=True)
        
        files_backed = 0
        total_size = 0
        
        for db_file in Path('.').glob('*.db'):
            dest = backup_path / db_file.name
            shutil.copy2(db_file, dest)
            files_backed += 1
            total_size += db_file.stat().st_size
        
        self.db.execute("INSERT INTO backups VALUES(?,?,?,?,?)",
                       (backup_id, time.time(), files_backed, total_size, 'completed'))
        self.db.commit()
        
        return {
            'backup_id': backup_id,
            'files': files_backed,
            'size_kb': round(total_size/1024, 2)
        }
    
    def restore_backup(self, backup_id):
        """Restore from backup"""
        backup_path = self.backup_dir / backup_id
        if not backup_path.exists():
            return False
        
        for file in backup_path.glob('*.db'):
            shutil.copy2(file, file.name)
        
        return True
    
    def list_backups(self):
        return [{
            'id': r[0], 'created': datetime.fromtimestamp(r[1]).strftime('%Y-%m-%d %H:%M'),
            'files': r[2], 'size_kb': round(r[3]/1024, 2)
        } for r in self.db.execute("SELECT * FROM backups ORDER BY created_at DESC")]

if __name__ == "__main__":
    backup = BackupSystem()
    
    print("=" * 50)
    print("💾 BACKUP TEST")
    print("=" * 50)
    
    # Create backup
    result = backup.create_backup()
    print(f"✅ Backup created: {result['backup_id']}")
    print(f"   Files: {result['files']}")
    print(f"   Size: {result['size_kb']} KB")
    
    # List backups
    backups = backup.list_backups()
    print(f"✅ Total backups: {len(backups)}")
    print("=" * 50)
