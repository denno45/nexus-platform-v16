#!/bin/bash
echo "=================================================="
echo "NEXUS CLOUDFLARE DEPLOYMENT"
echo "=================================================="

echo "1. Cleaning up..."
pkill -f nexus_v16
pkill -f cloudflared
sleep 3

echo "2. Starting Nexus server..."
nohup python nexus_v16.py > server.log 2>&1 &
sleep 3

echo "3. Verifying server..."
if curl -s http://localhost:8083/api/status > /dev/null; then
    echo "   Server running"
else
    echo "   Server failed"
    exit 1
fi

echo "4. Starting Cloudflare tunnel..."
nohup cloudflared tunnel --url http://localhost:8083 > tunnel.log 2>&1 &
sleep 10

echo "5. Getting public URL..."
URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' tunnel.log | head -1)

if [ -n "$URL" ]; then
    echo ""
    echo "=================================================="
    echo "NEXUS IS LIVE!"
    echo "=================================================="
    echo "Public URL: $URL"
    echo "=================================================="
else
    echo "Tunnel failed - check tunnel.log"
fi
