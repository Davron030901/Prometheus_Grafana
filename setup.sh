#!/bin/bash

echo "🚀 Prometheus + Grafana + Python Monitoring Setup"

# Create directories
mkdir -p prometheus grafana/provisioning/datasources grafana/provisioning/dashboards

echo "📁 Directories created"

# Start services
echo "🐳 Starting Docker containers..."
docker-compose up -d

echo "⏳ Waiting for services to start..."
sleep 30

echo "✅ Services started!"
echo "🔗 Access URLs:"
echo "  - Python App: http://localhost:8000"
echo "  - Prometheus: http://localhost:9090"  
echo "  - Grafana: http://localhost:3000 (admin/admin123)"

echo "📊 Testing endpoints..."
curl -s http://localhost:8000/health
echo ""
echo "First 10 lines of metrics:"
curl -s http://localhost:8000/metrics | head -10

echo ""
echo "🎯 Ready for monitoring!"
