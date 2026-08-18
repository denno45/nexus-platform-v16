#!/usr/bin/env python3
"""Simple SDK Test - Works with running server"""
import requests, hashlib, secrets

API = "http://localhost:8083"

# Create wallet
private_key = secrets.token_hex(32)
address = "nexus1" + hashlib.sha256(private_key.encode()).hexdigest()[:40]

print("=" * 50)
print("💼 NEXUS SDK TEST")
print("=" * 50)
print(f"Wallet: {address[:20]}...")
print("=" * 50)

# 1. Get status
print("\n1. Getting platform status...")
r = requests.get(f"{API}/api/status")
status = r.json()
print(f"   Platform: {status['platform']}")
print(f"   Version: {status['version']}")
print(f"   Anonymous: {status['anonymous']}")

# 2. Mine a block
print("\n2. Mining block...")
r = requests.post(f"{API}/api/mine", json={'data': 'SDK test block', 'miner': address[:10]})
print(f"   Response: {r.status_code}")

# 3. Join DAO
print("\n3. Joining DAO...")
r = requests.post(f"{API}/api/join", json={'address': address, 'tokens': 100})
print(f"   Response: {r.status_code}")

# 4. Send message
print("\n4. Sending message...")
r = requests.post(f"{API}/api/message", json={'sender': address, 'receiver': 'all', 'content': 'Hello from SDK!'})
print(f"   Response: {r.status_code}")

# 5. List item
print("\n5. Listing marketplace item...")
r = requests.post(f"{API}/api/marketplace/list", 
                 json={'seller': address, 'title': 'SDK Service', 'description': 'Test', 'price': 50})
print(f"   Response: {r.status_code}")

print("\n" + "=" * 50)
print("✅ SDK TEST COMPLETE")
print("=" * 50)
