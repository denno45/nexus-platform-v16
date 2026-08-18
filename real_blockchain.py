#!/usr/bin/env python3
"""REAL Blockchain with actual PoW and verification"""
import hashlib, time, json

class Block:
    def __init__(self, index, previous_hash, data, timestamp=None):
        self.index = index
        self.previous_hash = previous_hash
        self.data = data
        self.timestamp = timestamp or time.time()
        self.nonce = 0
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        block_string = f"{self.index}{self.previous_hash}{self.data}{self.timestamp}{self.nonce}"
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty):
        """REAL Proof of Work"""
        target = '0' * difficulty
        start = time.time()
        
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        
        mining_time = time.time() - start
        return mining_time

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis()]
        self.difficulty = 3
    
    def create_genesis(self):
        return Block(0, "0" * 64, "Genesis Block")
    
    def add_block(self, data):
        previous_block = self.chain[-1]
        new_block = Block(
            len(self.chain),
            previous_block.hash,
            data
        )
        mining_time = new_block.mine_block(self.difficulty)
        
        self.chain.append(new_block)
        return mining_time
    
    def is_valid(self):
        """REAL chain verification"""
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i-1]
            
            if current.hash != current.calculate_hash():
                return False
            
            if current.previous_hash != previous.hash:
                return False
        
        return True

if __name__ == "__main__":
    blockchain = Blockchain()
    
    print("=" * 50)
    print("⛓️ REAL BLOCKCHAIN TEST")
    print("=" * 50)
    
    # Mine 5 real blocks
    for i in range(5):
        time_taken = blockchain.add_block(f"Block {i+1} data")
        print(f"✅ Block {i+1} mined in {time_taken:.2f}s")
        print(f"   Hash: {blockchain.chain[-1].hash[:20]}...")
        print(f"   Nonce: {blockchain.chain[-1].nonce}")
    
    print(f"\nChain valid: {blockchain.is_valid()}")
    print(f"Total blocks: {len(blockchain.chain)}")
    print("=" * 50)
