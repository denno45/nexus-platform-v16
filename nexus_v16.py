#!/usr/bin/env python3
"""NEXUS ULTIMATE v16 - 19 SYSTEMS WITH MARKETPLACE"""
import json, time, hashlib, secrets
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from pathlib import Path
from datetime import datetime

from phantom_shield import PhantomShield
from quantum_mesh import QuantumMesh
from messaging import Messaging
from dao import DAO
from mining import Mining
from tokens import TokenSystem
from nft import NFT
from storage import Storage
from smart_contracts import SmartContracts
from farming import Farming
from liquidity import Liquidity
from bridge import Bridge
from reputation import Reputation
from escrow import Escrow
from multisig import MultiSig
from oracle import Oracle
from insurance import Insurance
from prediction import Prediction
from marketplace import Marketplace

class NexusV16:
    def __init__(self):
        self.did = "did:nexus:" + hashlib.sha256(secrets.token_hex(32).encode()).hexdigest()[:40]
        self.shield = PhantomShield()
        self.mesh = QuantumMesh(self.did)
        self.messaging = Messaging()
        self.dao = DAO()
        self.mining = Mining()
        self.tokens = TokenSystem()
        self.nft = NFT()
        self.storage = Storage()
        self.contracts = SmartContracts()
        self.farming = Farming()
        self.liquidity = Liquidity()
        self.bridge = Bridge()
        self.reputation = Reputation()
        self.escrow = Escrow()
        self.multisig = MultiSig()
        self.oracle = Oracle()
        self.insurance = Insurance()
        self.prediction = Prediction()
        self.marketplace = Marketplace()
        self.anon_id = self.shield.generate_anonymous_identity()
        
        print("=" * 60)
        print("🌐 NEXUS ULTIMATE v16 - 19 SYSTEMS")
        print("=" * 60)
        print(f"Anonymous: {self.anon_id['pseudonym']}")
        print("=" * 60)
        print("All 19 systems active including Marketplace!")
    
    def get_full_status(self):
        return {
            'platform': 'Nexus Ultimate',
            'version': '16.0.0',
            'anonymous': self.anon_id['pseudonym'],
            'shield': self.shield.get_status(),
            'mesh': self.mesh.get_status(),
            'messaging': self.messaging.get_status(),
            'dao': self.dao.get_status(),
            'mining': self.mining.get_status(),
            'tokens': self.tokens.get_status(),
            'nft': self.nft.get_status(),
            'storage': self.storage.get_status(),
            'contracts': self.contracts.get_status(),
            'farming': self.farming.get_status(),
            'liquidity': self.liquidity.get_status(),
            'bridge': self.bridge.get_status(),
            'reputation': self.reputation.get_status(),
            'escrow': self.escrow.get_status(),
            'multisig': self.multisig.get_status(),
            'oracle': self.oracle.get_status(),
            'insurance': self.insurance.get_status(),
            'prediction': self.prediction.get_status(),
            'marketplace': self.marketplace.get_status(),
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

class API(BaseHTTPRequestHandler):
    node = NexusV16()
    
    def do_GET(self):
        path = urlparse(self.path).path
        if path == '/' or path == '/dashboard':
            try:
                html = Path('live_dashboard.html').read_text()
                self.send_response(200)
                self.send_header('Content-Type', 'text/html')
                self.send_header('Content-Length', str(len(html.encode())))
                self.end_headers()
                self.wfile.write(html.encode())
                return
            except:
                pass
        if path == '/api/status':
            r = json.dumps(self.node.get_full_status(), indent=2).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(r)))
            self.end_headers()
            self.wfile.write(r)
        elif path == '/api/marketplace':
            r = json.dumps(self.node.marketplace.get_listings(), indent=2).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(r)))
            self.end_headers()
            self.wfile.write(r)
        elif path == '/':
            h = b"<h1>Nexus v16</h1><a href='/api/status'>Status</a><br><a href='/api/marketplace'>Marketplace</a>"
            self.send_response(200)
            self.send_header('Content-Type','text/html')
            self.end_headers()
            self.wfile.write(h)
        else:
            self.send_error(404)
    
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        data = json.loads(self.rfile.read(length)) if length > 0 else {}
        path = urlparse(self.path).path
        
        if path == '/api/mine':
            result = self.node.mining.mine(data.get('data',''), data.get('miner','anonymous'))
            r = json.dumps(result).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(r)))
            self.end_headers()
            self.wfile.write(r)
        
        elif path == '/api/join':
            self.node.dao.join(data.get('address',''), int(data.get('tokens',100)))
            r = json.dumps({'joined': True}).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(r)))
            self.end_headers()
            self.wfile.write(r)
        
        elif path == '/api/message':
            self.node.messaging.send(data.get('sender',''), data.get('receiver',''), data.get('content',''))
            r = json.dumps({'sent': True}).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(r)))
            self.end_headers()
            self.wfile.write(r)
        
        elif path == '/api/marketplace/list':
            self.node.marketplace.create_listing(
                data.get('seller',''),
                data.get('title',''),
                data.get('description',''),
                float(data.get('price',0)),
                data.get('category','other')
            )
            r = json.dumps({'listed': True}).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(r)))
            self.end_headers()
            self.wfile.write(r)
        
        elif path == '/api/marketplace/buy':
            ok = self.node.marketplace.buy(int(data.get('listing_id',0)), data.get('buyer',''))
            r = json.dumps({'bought': ok}).encode()
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(r)))
            self.end_headers()
            self.wfile.write(r)
        else:
            self.send_error(404)
    
    def log_message(self,*a): pass

if __name__ == "__main__":
    s = HTTPServer(('0.0.0.0', 8083), API)
    print("http://localhost:8083")
    s.serve_forever()
