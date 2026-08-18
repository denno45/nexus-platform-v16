#!/usr/bin/env python3
"""REAL File Storage with actual compression and deduplication"""
import hashlib, zlib, sqlite3, os
from pathlib import Path

class RealStorage:
    def __init__(self, path="real_storage"):
        self.path = Path(path)
        self.path.mkdir(exist_ok=True)
        self.db = sqlite3.connect("real_storage.db")
        self.db.execute("""CREATE TABLE IF NOT EXISTS files(
            hash TEXT PRIMARY KEY, name TEXT, original_size INTEGER,
            compressed_size INTEGER, created_at REAL)""")
        self.db.commit()
    
    def store(self, data, filename):
        """Store with REAL compression and deduplication"""
        file_hash = hashlib.sha256(data).hexdigest()
        
        # Check if already exists (deduplication)
        existing = self.db.execute("SELECT hash FROM files WHERE hash=?",
                                   (file_hash,)).fetchone()
        if existing:
            return file_hash, "already exists"
        
        # REAL compression
        compressed = zlib.compress(data, 9)
        
        # Save compressed file
        file_path = self.path / file_hash
        file_path.write_bytes(compressed)
        
        # Track metadata
        self.db.execute("INSERT INTO files VALUES(?,?,?,?,?)",
                       (file_hash, filename, len(data), len(compressed), __import__('time').time()))
        self.db.commit()
        
        compression_ratio = (1 - len(compressed)/len(data)) * 100
        return file_hash, f"compressed {compression_ratio:.1f}%"
    
    def retrieve(self, file_hash):
        """Retrieve and decompress"""
        file_path = self.path / file_hash
        if not file_path.exists():
            return None
        
        compressed = file_path.read_bytes()
        return zlib.decompress(compressed)
    
    def get_stats(self):
        files = self.db.execute("SELECT COUNT(*), SUM(original_size), SUM(compressed_size) FROM files").fetchone()
        return {
            'total_files': files[0] or 0,
            'original_size_kb': round((files[1] or 0)/1024, 2),
            'compressed_size_kb': round((files[2] or 0)/1024, 2),
            'space_saved_kb': round(((files[1] or 0) - (files[2] or 0))/1024, 2)
        }

if __name__ == "__main__":
    storage = RealStorage()
    
    print("=" * 50)
    print("📁 REAL STORAGE TEST")
    print("=" * 50)
    
    # Store large data
    test_data = b"Hello Nexus! " * 1000  # 12KB
    
    file_hash, result = storage.store(test_data, "test.txt")
    print(f"✅ Stored: {result}")
    print(f"   Hash: {file_hash[:20]}...")
    
    # Store same data (deduplication)
    file_hash2, result2 = storage.store(test_data, "duplicate.txt")
    print(f"✅ Duplicate: {result2}")
    
    # Retrieve
    retrieved = storage.retrieve(file_hash)
    print(f"✅ Retrieved: {len(retrieved)} bytes")
    print(f"   Match: {retrieved == test_data}")
    
    # Stats
    stats = storage.get_stats()
    print(f"\n📊 Storage Stats:")
    print(f"   Files: {stats['total_files']}")
    print(f"   Original: {stats['original_size_kb']} KB")
    print(f"   Compressed: {stats['compressed_size_kb']} KB")
    print(f"   Space saved: {stats['space_saved_kb']} KB")
    print("=" * 50)
