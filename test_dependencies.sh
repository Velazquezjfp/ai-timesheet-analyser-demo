#!/bin/bash

# Test script for dependency download functionality
# This script validates that the download works before Docker build

set -e

echo "🧪 Testing AI Timesheet Dependency Download"
echo "=========================================="

# Create test directory
TEST_DIR="/tmp/ai_test_$(date +%s)"
mkdir -p "$TEST_DIR"
cd "$TEST_DIR"

# Copy the download script
cp /home/javiervel/clients/bosenet/ai-timesheet/inference/docker_files_api_2/download_dependencies.sh .

# Fix line endings and make executable
sed -i 's/\r$//' download_dependencies.sh
chmod +x download_dependencies.sh

echo "📁 Test directory: $TEST_DIR"
echo ""

# Run the download script
echo "🚀 Running dependency download test..."
./download_dependencies.sh

echo ""
echo "🔍 Verification complete!"
echo "✅ Dependencies are ready for Docker build"

# Clean up
cd /
rm -rf "$TEST_DIR"

echo "🧹 Test directory cleaned up"
echo "🎉 Test completed successfully!"