import asyncio
import aiohttp
import random
import time
from concurrent.futures import ThreadPoolExecutor

class LoadTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.endpoints = [
            "/",
            "/health", 
            "/simulate-load",
            "/register-user",
            "/process-order",
            "/database-test",
            "/redis-test"
        ]
    
    async def make_request(self, session, endpoint):
        """Make a single request"""
        try:
            method = "POST" if endpoint in ["/register-user", "/process-order"] else "GET"
            
            if method == "POST":
                async with session.post(f"{self.base_url}{endpoint}") as response:
                    await response.text()
                    return response.status
            else:
                async with session.get(f"{self.base_url}{endpoint}") as response:
                    await response.text() 
                    return response.status
                    
        except Exception as e:
            print(f"Request failed: {e}")
            return 500
    
    async def run_load_test(self, duration_minutes=5, requests_per_second=10):
        """Run load test"""
        print(f"🔥 Starting load test for {duration_minutes} minutes at {requests_per_second} RPS")
        
        end_time = time.time() + (duration_minutes * 60)
        request_count = 0
        error_count = 0
        
        async with aiohttp.ClientSession() as session:
            while time.time() < end_time:
                tasks = []
                
                # Create requests for this second
                for _ in range(requests_per_second):
                    endpoint = random.choice(self.endpoints)
                    task = self.make_request(session, endpoint)
                    tasks.append(task)
                
                # Execute requests
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Count results
                for result in results:
                    request_count += 1
                    if isinstance(result, Exception) or result >= 400:
                        error_count += 1
                
                # Wait for next second
                await asyncio.sleep(1)
                
                if request_count % 100 == 0:
                    error_rate = (error_count / request_count) * 100
                    print(f"📊 Requests: {request_count}, Errors: {error_count} ({error_rate:.2f}%)")
        
        print(f"✅ Load test completed! Total requests: {request_count}, Errors: {error_count}")

if __name__ == "__main__":
    tester = LoadTester()
    asyncio.run(tester.run_load_test(duration_minutes=10, requests_per_second=20))
