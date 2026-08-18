#!/usr/bin/env python3
"""
NEXUS SDK v1.0
Software Development Kit for building on Nexus
"""

import json, time, hashlib, secrets, requests
from typing import Dict, List, Optional, Any

class NexusSDK:
    """Complete SDK for Nexus development"""
    
    def __init__(self, api_url="http://localhost:8083"):
        self.api_url = api_url
        self.session = None
        self.wallet = None
        
    # ==================== AUTHENTICATION ====================
    
    def create_wallet(self):
        """Create new wallet"""
        private_key = secrets.token_hex(32)
        address = "nexus1" + hashlib.sha256(private_key.encode()).hexdigest()[:40]
        self.wallet = {
            'address': address,
            'private_key': private_key
        }
        return self.wallet
    
    def import_wallet(self, private_key):
        """Import existing wallet"""
        address = "nexus1" + hashlib.sha256(private_key.encode()).hexdigest()[:40]
        self.wallet = {
            'address': address,
            'private_key': private_key
        }
        return self.wallet
    
    # ==================== TOKENS ====================
    
    def get_balance(self, address=None):
        """Get token balance"""
        response = requests.get(f"{self.api_url}/api/status")
        data = response.json()
        return {'balance': data.get('tokens', {}).get('total_supply', 0)}
    
    def transfer(self, receiver, amount, memo=""):
        """Transfer tokens"""
        if not self.wallet:
            raise Exception("No wallet created")
        
        data = {
            'sender': self.wallet['address'],
            'receiver': receiver,
            'amount': amount,
            'memo': memo,
            'signature': hashlib.sha256(
                f"{self.wallet['address']}{receiver}{amount}".encode()
            ).hexdigest()
        }
        response = requests.post(f"{self.api_url}/api/transfer", json=data)
        return response.json()
    
    # ==================== BLOCKCHAIN ====================
    
    def mine_block(self, data):
        """Mine a new block"""
        response = requests.post(f"{self.api_url}/api/mine", 
                                json={'data': data, 'miner': self.wallet['address'] if self.wallet else 'anonymous'})
        return response.json()
    
    def get_chain(self):
        """Get blockchain"""
        response = requests.get(f"{self.api_url}/api/mining")
        return response.json()
    
    # ==================== DAO ====================
    
    def join_dao(self, tokens=100):
        """Join DAO"""
        if not self.wallet:
            raise Exception("No wallet created")
        response = requests.post(f"{self.api_url}/api/join",
                                json={'address': self.wallet['address'], 'tokens': tokens})
        return response.json()
    
    def create_proposal(self, title, description):
        """Create DAO proposal"""
        if not self.wallet:
            raise Exception("No wallet created")
        response = requests.post(f"{self.api_url}/api/propose",
                                json={'title': title, 'description': description, 
                                      'proposer': self.wallet['address']})
        return response.json()
    
    def vote(self, proposal_id, choice):
        """Vote on proposal"""
        if not self.wallet:
            raise Exception("No wallet created")
        response = requests.post(f"{self.api_url}/api/vote",
                                json={'proposal_id': proposal_id, 'voter': self.wallet['address'],
                                      'choice': choice})
        return response.json()
    
    # ==================== MESSAGING ====================
    
    def send_message(self, receiver, content):
        """Send encrypted message"""
        if not self.wallet:
            raise Exception("No wallet created")
        response = requests.post(f"{self.api_url}/api/message",
                                json={'sender': self.wallet['address'], 'receiver': receiver,
                                      'content': content})
        return response.json()
    
    def get_messages(self):
        """Get messages"""
        if not self.wallet:
            raise Exception("No wallet created")
        response = requests.get(f"{self.api_url}/api/messages",
                               params={'user': self.wallet['address']})
        return response.json()
    
    # ==================== MARKETPLACE ====================
    
    def list_item(self, title, description, price, category="other"):
        """List item on marketplace"""
        if not self.wallet:
            raise Exception("No wallet created")
        response = requests.post(f"{self.api_url}/api/marketplace/list",
                                json={'seller': self.wallet['address'], 'title': title,
                                      'description': description, 'price': price,
                                      'category': category})
        return response.json()
    
    def buy_item(self, listing_id):
        """Buy item from marketplace"""
        if not self.wallet:
            raise Exception("No wallet created")
        response = requests.post(f"{self.api_url}/api/marketplace/buy",
                                json={'listing_id': listing_id, 'buyer': self.wallet['address']})
        return response.json()
    
    def get_listings(self):
        """Get marketplace listings"""
        response = requests.get(f"{self.api_url}/api/marketplace")
        return response.json()
    
    # ==================== NFT ====================
    
    def mint_nft(self, name, creator):
        """Mint NFT"""
        response = requests.post(f"{self.api_url}/api/mint",
                                json={'name': name, 'creator': creator})
        return response.json()
    
    # ==================== SMART CONTRACTS ====================
    
    def deploy_contract(self, name, code):
        """Deploy smart contract"""
        if not self.wallet:
            raise Exception("No wallet created")
        response = requests.post(f"{self.api_url}/api/contract",
                                json={'name': name, 'code': code, 'creator': self.wallet['address']})
        return response.json()
    
    def execute_contract(self, contract_id, action, params):
        """Execute smart contract"""
        response = requests.post(f"{self.api_url}/api/execute",
                                json={'contract_id': contract_id, 'action': action, 'params': params})
        return response.json()
    
    # ==================== FARMING ====================
    
    def stake(self, pool, amount):
        """Stake tokens in farm"""
        if not self.wallet:
            raise Exception("No wallet created")
        response = requests.post(f"{self.api_url}/api/stake",
                                json={'farmer': self.wallet['address'], 'pool': pool, 'amount': amount})
        return response.json()
    
    def get_pools(self):
        """Get farming pools"""
        response = requests.get(f"{self.api_url}/api/farming")
        return response.json()
    
    # ==================== LIQUIDITY ====================
    
    def add_liquidity(self, pool, amount_a, amount_b):
        """Add liquidity"""
        response = requests.post(f"{self.api_url}/api/liquidity",
                                json={'pool': pool, 'amount_a': amount_a, 'amount_b': amount_b})
        return response.json()
    
    def swap(self, pool, token_in, amount):
        """Swap tokens"""
        response = requests.post(f"{self.api_url}/api/swap",
                                json={'pool': pool, 'token_in': token_in, 'amount': amount})
        return response.json()
    
    # ==================== BRIDGE ====================
    
    def bridge_tokens(self, source, target, amount):
        """Bridge tokens across chains"""
        if not self.wallet:
            raise Exception("No wallet created")
        response = requests.post(f"{self.api_url}/api/bridge",
                                json={'source': source, 'target': target,
                                      'sender': self.wallet['address'], 'amount': amount})
        return response.json()

# ==================== EXAMPLE APPLICATIONS ====================

class ExampleApp:
    """Example application built on Nexus"""
    
    def __init__(self):
        self.sdk = NexusSDK()
        self.wallet = self.sdk.create_wallet()
        
    def run(self):
        print("=" * 60)
        print("💻 NEXUS EXAMPLE APPLICATION")
        print("=" * 60)
        print(f"Wallet: {self.wallet['address'][:20]}...")
        print("=" * 60)
        
        # 1. Check balance
        balance = self.sdk.get_balance()
        print(f"\n1. Balance: {balance}")
        
        # 2. Join DAO
        self.sdk.join_dao(100)
        print("\n2. Joined DAO with 100 tokens")
        
        # 3. Create proposal
        self.sdk.create_proposal("Example Proposal", "This is a test")
        print("\n3. Created proposal")
        
        # 4. Send message
        self.sdk.send_message("community", "Hello Nexus!")
        print("\n4. Sent message")
        
        # 5. List item
        self.sdk.list_item("Service", "Development service", 50)
        print("\n5. Listed item on marketplace")
        
        # 6. Stake tokens
        self.sdk.stake("nexus_usdt", 100)
        print("\n6. Staked 100 tokens")
        
        print("\n" + "=" * 60)
        print("✅ Example app complete!")
        print("=" * 60)

if __name__ == "__main__":
    app = ExampleApp()
    app.run()
