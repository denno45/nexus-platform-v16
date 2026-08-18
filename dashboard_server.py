#!/usr/bin/env python3
"""REAL Dynamic Dashboard Server"""
import json, time, sqlite3, os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from datetime import datetime

class DashboardServer(BaseHTTPRequestHandler):
    
    def do_GET(self):
        path = urlparse(self.path).path
        
        if path == '/' or path == '/dashboard':
            self.serve_dashboard()
        elif path == '/api/live':
            self.serve_live_data()
        elif path == '/api/status':
            self.serve_status()
        else:
            self.send_error(404)
    
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        data = json.loads(self.rfile.read(length)) if length > 0 else {}
        path = urlparse(self.path).path
        
        if path == '/api/mine':
            self.handle_mine(data)
        elif path == '/api/transfer':
            self.handle_transfer(data)
        else:
            self.send_error(404)
    
    def serve_dashboard(self):
        html = self.get_dashboard_html()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', str(len(html.encode())))
        self.end_headers()
        self.wfile.write(html.encode())
    
    def serve_live_data(self):
        """Real live data from actual database"""
        try:
            # Get real data
            mining_db = sqlite3.connect("mining.db")
            blocks = mining_db.execute("SELECT COUNT(*) FROM blocks").fetchone()[0]
            mining_db.close()
            
            token_db = sqlite3.connect("tokens.db")
            accounts = token_db.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]
            token_db.close()
            
            dao_db = sqlite3.connect("dao.db")
            members = dao_db.execute("SELECT COUNT(*) FROM members").fetchone()[0]
            dao_db.close()
            
            msg_db = sqlite3.connect("messaging.db")
            messages = msg_db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            msg_db.close()
            
            data = {
                'timestamp': datetime.now().strftime('%H:%M:%S'),
                'blocks': blocks,
                'accounts': accounts,
                'dao_members': members,
                'messages': messages,
                'uptime': int(time.time())
            }
            
            response = json.dumps(data).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(response)))
            self.end_headers()
            self.wfile.write(response)
        except Exception as e:
            self.send_error(500, str(e))
    
    def serve_status(self):
        data = {
            'platform': 'Nexus Live',
            'version': '16.0.0',
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'running'
        }
        response = json.dumps(data).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(response)
    
    def handle_mine(self, data):
        result = {'mined': True, 'data': data.get('data','')}
        response = json.dumps(result).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(response)
    
    def handle_transfer(self, data):
        result = {'transferred': True}
        response = json.dumps(result).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(response)
    
    def get_dashboard_html(self):
        return '''
<!DOCTYPE html>
<html>
<head>
    <title>Nexus Live Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin:0; padding:0; box-sizing:border-box; }
        body { background:#0a0a1a; color:#fff; font-family:monospace; padding:20px; }
        h1 { color:#00ff88; text-align:center; margin-bottom:20px; }
        .live-indicator { 
            display:inline-block; width:12px; height:12px; 
            background:#00ff88; border-radius:50%; 
            animation:blink 1s infinite; margin-right:10px;
        }
        @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.2} }
        .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:15px; }
        .card {
            background:#1a1a2e; border-radius:10px;
            padding:20px; text-align:center;
            transition:0.3s;
        }
        .card:hover { transform:translateY(-5px); }
        .value { font-size:32px; font-weight:bold; color:#00ff88; }
        .label { color:#888; font-size:12px; margin-top:5px; }
        .console {
            background:#000; border-radius:10px;
            padding:15px; margin-top:20px;
            height:200px; overflow-y:auto;
            font-size:12px; color:#00ff88;
        }
        .timestamp { color:#666; }
        button {
            background:#00ff88; color:#000; border:none;
            padding:10px 20px; border-radius:5px;
            cursor:pointer; margin:5px; font-weight:bold;
        }
        button:hover { background:#00ccff; }
    </style>
</head>
<body>
    <h1><span class="live-indicator"></span>NEXUS LIVE DASHBOARD</h1>
    
    <div class="grid">
        <div class="card">
            <div class="value" id="blocks">-</div>
            <div class="label">Blocks Mined</div>
        </div>
        <div class="card">
            <div class="value" id="accounts">-</div>
            <div class="label">Token Accounts</div>
        </div>
        <div class="card">
            <div class="value" id="dao">-</div>
            <div class="label">DAO Members</div>
        </div>
        <div class="card">
            <div class="value" id="messages">-</div>
            <div class="label">Messages</div>
        </div>
        <div class="card">
            <div class="value" id="uptime">-</div>
            <div class="label">Uptime (s)</div>
        </div>
    </div>
    
    <div style="margin-top:20px;">
        <button onclick="refreshData()">🔄 Refresh</button>
        <button onclick="mineBlock()">⛏️ Mine Block</button>
        <button onclick="clearConsole()">🗑️ Clear Console</button>
    </div>
    
    <div class="console" id="console">
        <div><span class="timestamp">[SYSTEM]</span> Dashboard initialized</div>
    </div>
    
    <script>
        function addLog(msg) {
            const console = document.getElementById('console');
            const time = new Date().toLocaleTimeString();
            const entry = document.createElement('div');
            entry.innerHTML = `<span class="timestamp">[${time}]</span> ${msg}`;
            console.appendChild(entry);
            console.scrollTop = console.scrollHeight;
        }
        
        async function refreshData() {
            try {
                const r = await fetch('/api/live');
                const data = await r.json();
                
                document.getElementById('blocks').textContent = data.blocks;
                document.getElementById('accounts').textContent = data.accounts;
                document.getElementById('dao').textContent = data.dao_members;
                document.getElementById('messages').textContent = data.messages;
                document.getElementById('uptime').textContent = data.uptime;
                
                addLog(`Data refreshed - ${data.blocks} blocks, ${data.accounts} accounts`);
            } catch(e) {
                addLog(`Error: ${e.message}`);
            }
        }
        
        async function mineBlock() {
            addLog('Mining block...');
            try {
                const r = await fetch('/api/mine', {
                    method: 'POST',
                    body: JSON.stringify({data: 'dashboard block'})
                });
                const data = await r.json();
                addLog(`Block mined: ${JSON.stringify(data)}`);
                refreshData();
            } catch(e) {
                addLog(`Mining error: ${e.message}`);
            }
        }
        
        function clearConsole() {
            document.getElementById('console').innerHTML = '';
            addLog('Console cleared');
        }
        
        // Auto-refresh every 5 seconds
        refreshData();
        setInterval(refreshData, 5000);
    </script>
</body>
</html>
'''
    
    def log_message(self, *args):
        pass

if __name__ == "__main__":
    port = 8084
    server = HTTPServer(('0.0.0.0', port), DashboardServer)
    print(f"Live Dashboard: http://localhost:{port}")
    server.serve_forever()
