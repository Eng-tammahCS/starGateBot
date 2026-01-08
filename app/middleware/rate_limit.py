"""
Rate limiting middleware for production use
"""
import time
from typing import Dict, Tuple
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logger import logger

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, calls: int = 100, period: int = 60):
        super().__init__(app)
        self.calls = calls
        self.period = period
        self.clients: Dict[str, Tuple[int, float]] = {}
    
    async def dispatch(self, request: Request, call_next):
        # Get client IP
        client_ip = request.client.host
        
        # Skip rate limiting for health checks
        if request.url.path in ["/health", "/"]:
            return await call_next(request)
        
        current_time = time.time()
        
        # Clean old entries
        self._cleanup_old_entries(current_time)
        
        # Check rate limit
        if client_ip in self.clients:
            count, first_request_time = self.clients[client_ip]
            
            if current_time - first_request_time < self.period:
                if count >= self.calls:
                    logger.warning(f"Rate limit exceeded for IP: {client_ip}")
                    raise HTTPException(
                        status_code=429,
                        detail="Rate limit exceeded. Please try again later."
                    )
                else:
                    self.clients[client_ip] = (count + 1, first_request_time)
            else:
                # Reset counter for new period
                self.clients[client_ip] = (1, current_time)
        else:
            # First request from this IP
            self.clients[client_ip] = (1, current_time)
        
        return await call_next(request)
    
    def _cleanup_old_entries(self, current_time: float):
        """Remove entries older than the rate limit period"""
        expired_ips = [
            ip for ip, (_, first_time) in self.clients.items()
            if current_time - first_time > self.period
        ]
        
        for ip in expired_ips:
            del self.clients[ip]