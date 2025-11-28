#!/bin/bash
# AI Inference Stack Startup Script
#This script is only for testing the inferencing endpoint, is recommended to just follow README and start the services on developemtn and production as needed by using deploy.sh file. 

echo "🚀 Starting AI Inference Stack..."
echo "=================================="

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    echo "💡 Make sure your GOOGLE_API_KEY is configured"
    exit 1
fi

# Create shared data directory if it doesn't exist
echo "📁 Creating shared data directory..."
mkdir -p shared/data

# Initialize database if it doesn't exist
if [ ! -f "shared/data/inference_results.db" ]; then
    echo "🗄️  Initializing database..."
    python init_database.py
else
    echo "✅ Database already exists"
fi

# Start the stack with docker-compose
echo "🐳 Starting Docker services..."
echo ""
echo "Services will be available at:"
echo "  📊 Inference API:    http://localhost:8000"
echo "  📈 Dashboard:        http://localhost:8001"
echo "  📋 API Documentation: http://localhost:8000/docs"
echo ""

docker-compose up --build

echo ""
echo "🛑 Services stopped"