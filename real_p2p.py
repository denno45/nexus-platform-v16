#!/usr/bin/env python3
"""REAL P2P Networking using actual sockets"""
import socket, threading, json, time

class RealP2P:
    def __init__(self, port=9001):
        self.port = port
        self.peers = {}
        self.running = False
        self.socket = None
    
    def start_server(self):
        """Start REAL TCP server"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind(('0.0.0.0', self.port))
        self.socket.listen(10)
        self.running = True
        
        print(f"✅ REAL P2P server on port {self.port}")
        
        threading.Thread(target=self._accept_loop, daemon=True).start()
    
    def _accept_loop(self):
        while self.running:
            try:
                client, addr = self.socket.accept()
                data = client.recv(4096)
                if data:
                    msg = json.loads(data.decode())
                    print(f"📨 Received from {addr[0]}: {msg.get('message', '')}")
                client.close()
            except:
                pass
    
    def send_message(self, ip, port, message):
        """Send REAL message to peer"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((ip, port))
            sock.send(json.dumps({'message': message}).encode())
            sock.close()
            return True
        except Exception as e:
            print(f"❌ Send failed: {e}")
            return False

if __name__ == "__main__":
    p2p = RealP2P()
    p2p.start_server()
    
    print("\n💡 This is REAL P2P:")
    print("1. It uses actual TCP sockets")
    print("2. Can connect to real devices")
    print("3. Actually sends/receives data")
    
    # Keep running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        p2p.running = False
        print("\nStopped")
