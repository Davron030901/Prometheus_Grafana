import time
import asyncio
import random
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
import uvicorn
from prometheus_client import (
    Counter, Histogram, Gauge, generate_latest, 
    CONTENT_TYPE_LATEST, CollectorRegistry, REGISTRY, multiprocess, start_http_server
)
import psutil
import redis
import psycopg2
from contextlib import asynccontextmanager
import logging
import os

# Clear existing metrics if running in development
if "PROMETHEUS_MULTIPROC_DIR" not in os.environ:
    REGISTRY._collector_to_names.clear()
    REGISTRY._names_to_collectors.clear()

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency',
    ['method', 'endpoint']
)

ACTIVE_REQUESTS = Gauge(
    'http_requests_active',
    'Active HTTP requests'
)

# System metrics
CPU_USAGE = Gauge('system_cpu_usage_percent', 'CPU usage percentage')
MEMORY_USAGE = Gauge('system_memory_usage_percent', 'Memory usage percentage')
DISK_USAGE = Gauge('system_disk_usage_percent', 'Disk usage percentage')

# Database metrics
DB_CONNECTIONS = Gauge('database_connections_active', 'Active database connections')
DB_QUERY_TIME = Histogram('database_query_duration_seconds', 'Database query time')

# Redis metrics
REDIS_CONNECTIONS = Gauge('redis_connections_active', 'Active Redis connections')
REDIS_OPERATIONS = Counter('redis_operations_total', 'Total Redis operations', ['operation'])

# Business metrics
USER_REGISTRATIONS = Counter('user_registrations_total', 'Total user registrations')
ORDER_PROCESSING_TIME = Histogram('order_processing_duration_seconds', 'Order processing time')
ACTIVE_USERS = Gauge('active_users_count', 'Number of active users')

class MetricsCollector:
    def __init__(self):
        self.redis_client = None
        self.db_connection = None
        
    async def setup_connections(self):
        """Setup database and Redis connections"""
        try:
            # Redis connection
            self.redis_client = redis.Redis(host='redis', port=6379, decode_responses=True)
            self.redis_client.ping()
            logger.info("Redis connection established")
            
            # PostgreSQL connection
            self.db_connection = psycopg2.connect(
                host="postgres",
                database="monitoring_db",
                user="postgres",
                password="postgres123"
            )
            logger.info("Database connection established")
            
        except Exception as e:
            logger.error(f"Connection setup failed: {e}")

    def collect_system_metrics(self):
        """Collect system metrics"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            CPU_USAGE.set(cpu_percent)
            
            # Memory usage
            memory = psutil.virtual_memory()
            MEMORY_USAGE.set(memory.percent)
            
            # Disk usage
            disk = psutil.disk_usage('/')
            DISK_USAGE.set(disk.percent)
            
            logger.info(f"System metrics - CPU: {cpu_percent}%, Memory: {memory.percent}%, Disk: {disk.percent}%")
            
        except Exception as e:
            logger.error(f"System metrics collection failed: {e}")

    async def collect_database_metrics(self):
        """Collect database metrics"""
        try:
            if self.db_connection:
                with self.db_connection.cursor() as cursor:
                    start_time = time.time()
                    cursor.execute("SELECT COUNT(*) FROM pg_stat_activity WHERE state = 'active';")
                    active_connections = cursor.fetchone()[0]
                    query_time = time.time() - start_time
                    
                    DB_CONNECTIONS.set(active_connections)
                    DB_QUERY_TIME.observe(query_time)
                    
        except Exception as e:
            logger.error(f"Database metrics collection failed: {e}")

    async def collect_redis_metrics(self):
        """Collect Redis metrics"""
        try:
            if self.redis_client:
                info = self.redis_client.info()
                REDIS_CONNECTIONS.set(info.get('connected_clients', 0))
                
        except Exception as e:
            logger.error(f"Redis metrics collection failed: {e}")

metrics_collector = MetricsCollector()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await metrics_collector.setup_connections()
    
    # Start background metrics collection
    asyncio.create_task(background_metrics_collection())
    
    yield
    
    # Shutdown
    if metrics_collector.db_connection:
        metrics_collector.db_connection.close()

app = FastAPI(title="Python Monitoring Demo", lifespan=lifespan)

async def background_metrics_collection():
    """Background task to collect metrics periodically"""
    while True:
        try:
            metrics_collector.collect_system_metrics()
            await metrics_collector.collect_database_metrics()
            await metrics_collector.collect_redis_metrics()
            
            # Simulate active users
            ACTIVE_USERS.set(random.randint(50, 200))
            
        except Exception as e:
            logger.error(f"Background metrics collection failed: {e}")
            
        await asyncio.sleep(10)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """Middleware to collect HTTP metrics"""
    start_time = time.time()
    
    ACTIVE_REQUESTS.inc()
    
    response = await call_next(request)
    
    # Calculate request duration
    request_duration = time.time() - start_time
    
    # Record metrics
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    
    REQUEST_LATENCY.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(request_duration)
    
    ACTIVE_REQUESTS.dec()
    
    return response

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(generate_latest(REGISTRY), media_type=CONTENT_TYPE_LATEST)

@app.get("/")
async def root():
    return {"message": "Python Monitoring Demo", "status": "healthy"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": time.time()}

@app.get("/simulate-load")
async def simulate_load():
    """Simulate application load for testing"""
    # Simulate processing time
    processing_time = random.uniform(0.1, 2.0)
    await asyncio.sleep(processing_time)
    
    # Simulate random errors
    if random.random() < 0.1:  # 10% error rate
        raise HTTPException(status_code=500, detail="Simulated error")
    
    return {"message": "Load simulation completed", "processing_time": processing_time}

@app.post("/register-user")
async def register_user():
    """Simulate user registration"""
    start_time = time.time()
    
    # Simulate registration process
    await asyncio.sleep(random.uniform(0.5, 1.5))
    
    USER_REGISTRATIONS.inc()
    
    # Store in Redis
    if metrics_collector.redis_client:
        try:
            user_id = f"user_{int(time.time())}"
            metrics_collector.redis_client.set(f"user:{user_id}", "registered")
            REDIS_OPERATIONS.labels(operation='set').inc()
        except Exception as e:
            logger.error(f"Redis operation failed: {e}")
    
    return {"message": "User registered successfully", "user_id": user_id}

@app.post("/process-order")
async def process_order():
    """Simulate order processing"""
    start_time = time.time()
    
    # Simulate order processing
    processing_time = random.uniform(1.0, 3.0)
    await asyncio.sleep(processing_time)
    
    ORDER_PROCESSING_TIME.observe(processing_time)
    
    return {"message": "Order processed", "processing_time": processing_time}

@app.get("/database-test")
async def database_test():
    """Test database connection and metrics"""
    try:
        if metrics_collector.db_connection:
            with metrics_collector.db_connection.cursor() as cursor:
                start_time = time.time()
                cursor.execute("SELECT version();")
                result = cursor.fetchone()
                query_time = time.time() - start_time
                
                DB_QUERY_TIME.observe(query_time)
                
                return {"database_version": result[0], "query_time": query_time}
        else:
            raise HTTPException(status_code=503, detail="Database connection not available")
            
    except Exception as e:
        logger.error(f"Database test failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/redis-test")  
async def redis_test():
    """Test Redis connection"""
    try:
        if metrics_collector.redis_client:
            start_time = time.time()
            metrics_collector.redis_client.set("test_key", "test_value")
            value = metrics_collector.redis_client.get("test_key")
            operation_time = time.time() - start_time
            
            REDIS_OPERATIONS.labels(operation='get').inc()
            REDIS_OPERATIONS.labels(operation='set').inc()
            
            return {"redis_test": "success", "value": value, "operation_time": operation_time}
        else:
            raise HTTPException(status_code=503, detail="Redis connection not available")
            
    except Exception as e:
        logger.error(f"Redis test failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))