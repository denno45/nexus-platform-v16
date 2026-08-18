#!/usr/bin/env python3
"""REAL Search System"""
import json, sqlite3, time

class SearchSystem:
    def __init__(self):
        self.db = sqlite3.connect("search.db", check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS documents(
            id TEXT PRIMARY KEY, title TEXT, content TEXT,
            tags TEXT, created_at REAL)""")
        self.db.commit()
    
    def index_document(self, doc_id, title, content, tags=""):
        """Index document for search"""
        self.db.execute("INSERT OR REPLACE INTO documents VALUES(?,?,?,?,?)",
                       (doc_id, title, content, tags, time.time()))
        self.db.commit()
        return True
    
    def search(self, query):
        """Search documents"""
        results = self.db.execute("""SELECT * FROM documents WHERE 
                                    title LIKE ? OR content LIKE ? OR tags LIKE ?
                                    ORDER BY created_at DESC""",
                                 (f"%{query}%", f"%{query}%", f"%{query}%")).fetchall()
        return [{
            'id': r[0], 'title': r[1], 'snippet': r[2][:100],
            'tags': r[3]
        } for r in results]
    
    def get_stats(self):
        return {
            'documents': self.db.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
        }

if __name__ == "__main__":
    search = SearchSystem()
    
    print("=" * 50)
    print("🔍 SEARCH TEST")
    print("=" * 50)
    
    # Index documents
    search.index_document("doc1", "Blockchain Guide", "Learn blockchain development", "blockchain,python")
    search.index_document("doc2", "DeFi Tutorial", "DeFi farming and liquidity", "defi,farming")
    search.index_document("doc3", "NFT Guide", "Create and trade NFTs", "nft,marketplace")
    
    # Search
    results = search.search("blockchain")
    print(f"✅ Found {len(results)} results for 'blockchain'")
    
    results2 = search.search("defi")
    print(f"✅ Found {len(results2)} results for 'defi'")
    
    print(f"📊 Stats: {search.get_stats()}")
    print("=" * 50)
