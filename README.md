# Prometheus + Grafana + Python Monitoring Guide

Bu loyiha orqali siz to'liq monitoring tizimini

## 🏗️ Loyiha Strukturasi

```
Prometheus_Grafana/
├── docker-compose.yml       # Docker konteynerlar konfiguratsiyasi
├── Dockerfile              # Python ilovasi uchun Docker image
├── requirements.txt        # Python dependencies
├── main.py                 # Asosiy FastAPI ilovasi
├── load_test.py           # Load testing scripti
├── debug.py               # Debugging va service checking
├── setup.sh               # Loyihani ishga tushirish scripti
├── prometheus/
│   ├── prometheus.yml     # Prometheus konfiguratsiyasi
│   └── alert.rules        # Alert qoidalari
└── grafana/
    └── provisioning/
        ├── datasources/
        │   └── prometheus.yml
        └── dashboards/
            ├── dashboard.yml
            └── monitoring_dashboard.json
```

## 🚀 Ishga Tushirish

1. **Setup scriptini ishga tushiring:**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

2. **Yoki qo'lda ishga tushiring:**
   ```bash
   docker-compose up -d
   ```

3. **Servicelarga kirib ko'ring:**
   - Python App: http://localhost:8000
   - Prometheus: http://localhost:9090
   - Grafana: http://localhost:3000 (admin/admin123)

## 📊 Endpoints

- `/` - Asosiy sahifa
- `/health` - Health check
- `/metrics` - Prometheus metrics
- `/simulate-load` - Load simulation
- `/register-user` - User ro'yxatdan o'tkazish (POST)
- `/process-order` - Buyurtma qayta ishlash (POST)
- `/database-test` - Database test
- `/redis-test` - Redis test

## 🔧 Debugging

```bash
python debug.py
```

## 📈 Load Testing

Load test o'tkazish uchun:
```bash
python load_test.py
```
