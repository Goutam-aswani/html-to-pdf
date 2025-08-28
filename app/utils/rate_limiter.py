import asyncio
from collections import defaultdict
import time
from fastapi import HTTPException

class RequestRateLimiter:
    def __init__(self, max_requests: int = 10, time_window: int = 60):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = defaultdict(list)
        self.semaphore = asyncio.Semaphore(max_requests)
    
    async def acquire(self, client_id: str = "default"):
        """Acquire permission to process request"""
        async with self.semaphore:
            current_time = time.time()
            # Clean old requests
            self.requests[client_id] = [
                req_time for req_time in self.requests[client_id]
                if current_time - req_time < self.time_window
            ]
            # Check rate limit
            if len(self.requests[client_id]) >= self.max_requests:
                raise HTTPException(
                    status_code=429, 
                    detail="Rate limit exceeded"
                )
            self.requests[client_id].append(current_time)
            return True
