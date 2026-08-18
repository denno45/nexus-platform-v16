#!/usr/bin/env python3
"""REAL File Upload/Download Server"""
import json, os, hashlib
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

class UploadHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        path = urlparse(self.path).path
        
        if path == '/upload':
            content_length = int(self.headers.get('Content-Length', 0))
            file_data = self.rfile.read(content_length)
            
            # Save file
            file_hash = hashlib.sha256(file_data).hexdigest()[:16]
            filename = f"uploads/{file_hash}"
            os.makedirs("uploads", exist_ok=True)
            
            with open(filename, 'wb') as f:
                f.write(file_data)
            
            response = json.dumps({
                'uploaded': True,
                'hash': file_hash,
                'size': len(file_data)
            }).encode()
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(response)))
            self.end_headers()
            self.wfile.write(response)
    
    def do_GET(self):
        path = urlparse(self.path).path
        
        if path.startswith('/download/'):
            file_hash = path.split('/')[-1]
            filename = f"uploads/{file_hash}"
            
            if os.path.exists(filename):
                with open(filename, 'rb') as f:
                    data = f.read()
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/octet-stream')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            else:
                self.send_error(404)
    
    def log_message(self, *args):
        pass

if __name__ == "__main__":
    server = HTTPServer(('0.0.0.0', 8086), UploadHandler)
    print("File server on port 8086")
    server.serve_forever()
