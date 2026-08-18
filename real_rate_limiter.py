#!/usr/bin/env python3
"""REAL Rate Limiting with token bucket algorithm"""
import time, threading
from collections import defaultdict

class RealRateLimiter:
    def __init__(self, max_requests=10, window_seconds=60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(list)
        self.blocked = {}
        self.lock = threading.Lock()
    
    def is_allowed(self, client_id):
        """REAL rate limiting check"""
        with self.lock:
            now = time.time()
            
            # Clean old requests
            self.requests[client_id] = [
                t for t in self.requests[client_id] 
                if now - t < self.window_seconds
            ]
            
            # Check if blocked
            if client_id in self.blocked:
                if now < self.blocked[client_id]:
                    return False
                else:
                    del self.blocked[client_id]
            
            # Check rate
            if len(self.requests[client_id]) >= self.max_requests:
                self.blocked[client_id] = now + 300  # Block for 5 min
                return False
            
            self.requests[client_id].append(now)
            return True
    
    def get_status(self, client_id):
        """Get request count"""
        now = time.time()
        recent = [t for t in self.requests.get(client_id, []) if now - t < 60]
        return {
            'requests_last_minute': len(recent),
            'blocked': client_id in self.blocked
        }

if __name__ == "__main__":
    limiter = RealRateLimiter(max_requests=5)
    
    print("=" * 50)
    print("🛡️ REAL RATE LIMITER TEST")
    print("=" * 50)
    
    # Test rate limiting
    for i in range(7):
        allowed = limiter.is_allowed("user_1")
        print(f"Request {i+1}: {'✅ Allowed' if allowed else '❌ Blocked'}")
    
    print(f"\nFinal status: {limiter.get_status('user_1')}")
    print("=" * 50)
