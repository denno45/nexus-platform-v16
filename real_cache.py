#!/usr/bin/env python3
"""REAL LRU Cache implementation"""
from collections import OrderedDict
import time

class RealCache:
    def __init__(self, max_size=100):
        self.max_size = max_size
        self.cache = OrderedDict()
        self.hits = 0
        self.misses = 0
    
    def get(self, key):
        """Get from cache"""
        if key in self.cache:
            # Move to end (most recently used)
            self.cache.move_to_end(key)
            self.hits += 1
            return self.cache[key]
        
        self.misses += 1
        return None
    
    def put(self, key, value):
        """Put in cache"""
        if key in self.cache:
            self.cache.move_to_end(key)
        else:
            if len(self.cache) >= self.max_size:
                # Remove least recently used
                self.cache.popitem(last=False)
        
        self.cache[key] = value
    
    def get_hit_rate(self):
        total = self.hits + self.misses
        return (self.hits / total * 100) if total > 0 else 0
    
    def get_stats(self):
        return {
            'size': len(self.cache),
            'max_size': self.max_size,
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': f"{self.get_hit_rate():.1f}%"
        }

if __name__ == "__main__":
    cache = RealCache(max_size=3)
    
    print("=" * 50)
    print("🚀 REAL CACHE TEST")
    print("=" * 50)
    
    # Put data
    cache.put("key1", "value1")
    cache.put("key2", "value2")
    cache.put("key3", "value3")
    print("✅ Added 3 items")
    
    # Get data (hits)
    cache.get("key1")
    cache.get("key2")
    print("✅ 2 cache hits")
    
    # Get missing (miss)
    cache.get("nonexistent")
    print("✅ 1 cache miss")
    
    # Add 4th item (evicts LRU)
    cache.put("key4", "value4")
    print("✅ Added 4th item (evicted LRU)")
    
    print(f"\n📊 Cache Stats:")
    stats = cache.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    print("=" * 50)
