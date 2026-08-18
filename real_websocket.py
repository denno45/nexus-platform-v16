#!/usr/bin/env python3
"""REAL WebSocket-like Server using HTTP Long Polling"""
import json, time, threading, queue
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

class RealTimeServer:
    def __init__(self):
        self.clients = []
        self.message_queue = queue.Queue()
        self.running = True
        
    def broadcast(self, message):
        """Broadcast to all clients"""
        self.message_queue.put(message)
    
    def get_updates(self, timeout=30):
        """Long polling for updates"""
        try:
            return self.message_queue.get(timeout=timeout)
        except queue.Empty:
            return None

class RealtimeHandler(BaseHTTPRequestHandler):
    server_instance = None
    
    def do_GET(self):
        path = urlparse(self.path).path
        
        if path == '/subscribe':
            # Long polling
            update = self.server_instance.get_updates()
            if update:
                self._json(update)
            else:
                self._json({'timeout': True})
        
        elif path == '/publish':
            self._json({'message': 'Use POST to publish'})
        
        else:
            self.send_error(404)
    
    def do_POST(self):
        path = urlparse(self.path).path
        
        if path == '/publish':
            length = int(self.headers.get('Content-Length', 0))
            data = json.loads(self.rfile.read(length))
            message = data.get('message', '')
            self.server_instance.broadcast(message)
            self._json({'published': True})
    
    def _json(self, data):
        response = json.dumps(data).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(response)))
        self.end_headers()
        self.wfile.write(response)
    
    def log_message(self, *args):
        pass

if __name__ == "__main__":
    server = RealTimeServer()
    RealtimeHandler.server_instance = server
    
    httpd = HTTPServer(('0.0.0.0', 8085), RealtimeHandler)
    print("Real-time server on port 8085")
    httpd.serve_forever()
