import requests
import json

def check_services():
    """Check if all services are running"""
    services = {
        "Python App": "http://localhost:8000/health",
        "Prometheus": "http://localhost:9090/-/healthy",
        "Grafana": "http://localhost:3000/api/health"
    }
    
    for name, url in services.items():
        try:
            response = requests.get(url, timeout=5)
            status = "✅ OK" if response.status_code == 200 else f"❌ Error {response.status_code}"
            print(f"{name}: {status}")
        except Exception as e:
            print(f"{name}: ❌ Connection failed - {e}")

def check_metrics():
    """Check if metrics are being generated"""
    try:
        response = requests.get("http://localhost:8000/metrics")
        if "http_requests_total" in response.text:
            print("✅ Metrics are being generated")
        else:
            print("❌ No metrics found")
    except Exception as e:
        print(f"❌ Metrics check failed - {e}")

if __name__ == "__main__":
    print("🔍 Checking services...")
    check_services()
    print("\n🔍 Checking metrics...")
    check_metrics()
