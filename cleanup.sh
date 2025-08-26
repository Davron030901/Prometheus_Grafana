#!/bin/bash

echo "🧹 Cleanup Prometheus Grafana Monitoring Stack"

# Stop and remove all containers
echo "🛑 Stopping all containers..."
docker compose down -v --remove-orphans

# Remove any orphaned images
echo "🗑️ Removing images..."
docker image rm prometheus_grafana-python-app 2>/dev/null || true

# Remove volumes
echo "📁 Removing volumes..."
docker volume rm prometheus_grafana_grafana-storage 2>/dev/null || true
docker volume rm prometheus_grafana_postgres-data 2>/dev/null || true

# Remove network
echo "🌐 Removing network..."
docker network rm prometheus_grafana_monitoring 2>/dev/null || true

echo "✅ Cleanup completed!"
echo "💡 To restart the stack, run: ./setup.sh"
