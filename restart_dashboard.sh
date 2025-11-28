#!/bin/bash
echo "🔄 Restarting Dashboard with JavaScript fixes..."

# Rebuild and restart just the dashboard service
docker-compose up -d --build dashboard

echo "✅ Dashboard restarted!"
echo "🌐 Dashboard: http://localhost:8001"
echo "📊 Try refreshing your browser"