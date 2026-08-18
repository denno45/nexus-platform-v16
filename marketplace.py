#!/usr/bin/env python3
"""Complete Marketplace System"""
import json, time, hashlib, sqlite3

class Marketplace:
    def __init__(self):
        self.db = sqlite3.connect("marketplace.db", check_same_thread=False)
        
        # Listings table
        self.db.execute("""CREATE TABLE IF NOT EXISTS listings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seller TEXT, title TEXT, description TEXT,
            price REAL, category TEXT, created_at REAL,
            active INTEGER DEFAULT 1)""")
        
        # Orders table
        self.db.execute("""CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER, buyer TEXT, seller TEXT,
            price REAL, status TEXT, created_at REAL)""")
        
        # Reviews table
        self.db.execute("""CREATE TABLE IF NOT EXISTS reviews(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seller TEXT, buyer TEXT, rating INTEGER,
            comment TEXT, created_at REAL)""")
        
        # Categories
        self.categories = ['electronics', 'digital', 'services', 'art', 'other']
        self.db.commit()
    
    def create_listing(self, seller, title, description, price, category='other'):
        self.db.execute("""INSERT INTO listings(seller,title,description,price,category,created_at)
                          VALUES(?,?,?,?,?,?)""",
                       (seller, title, description, price, category, time.time()))
        self.db.commit()
        return True
    
    def buy(self, listing_id, buyer):
        listing = self.db.execute("SELECT * FROM listings WHERE id=? AND active=1",
                                  (listing_id,)).fetchone()
        if not listing:
            return False
        
        seller = listing[1]
        price = listing[4]
        
        self.db.execute("""INSERT INTO orders(listing_id,buyer,seller,price,status,created_at)
                          VALUES(?,?,?,?,?,?)""",
                       (listing_id, buyer, seller, price, 'pending', time.time()))
        self.db.execute("UPDATE listings SET active=0 WHERE id=?", (listing_id,))
        self.db.commit()
        return True
    
    def add_review(self, seller, buyer, rating, comment=""):
        self.db.execute("""INSERT INTO reviews(seller,buyer,rating,comment,created_at)
                          VALUES(?,?,?,?,?)""",
                       (seller, buyer, rating, comment, time.time()))
        self.db.commit()
        return True
    
    def get_listings(self, category=None):
        if category:
            return [{"id":r[0],"seller":r[1],"title":r[2],"price":r[4],
                    "category":r[5]}
                    for r in self.db.execute(
                        "SELECT * FROM listings WHERE active=1 AND category=? ORDER BY created_at DESC",
                        (category,)).fetchall()]
        return [{"id":r[0],"seller":r[1],"title":r[2],"price":r[4],
                "category":r[5]}
                for r in self.db.execute(
                    "SELECT * FROM listings WHERE active=1 ORDER BY created_at DESC").fetchall()]
    
    def get_orders(self, user):
        return [{"id":r[0],"listing_id":r[1],"buyer":r[2],"seller":r[3],
                "price":r[4],"status":r[5]}
                for r in self.db.execute(
                    "SELECT * FROM orders WHERE buyer=? OR seller=? ORDER BY created_at DESC",
                    (user, user)).fetchall()]
    
    def get_status(self):
        return {
            'active_listings': self.db.execute("SELECT COUNT(*) FROM listings WHERE active=1").fetchone()[0],
            'total_orders': self.db.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
            'reviews': self.db.execute("SELECT COUNT(*) FROM reviews").fetchone()[0],
            'categories': len(self.categories),
            'total_volume': self.db.execute("SELECT SUM(price) FROM orders").fetchone()[0] or 0
        }
