from fastapi import Request
import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        auth_header = request.headers.get("Authorization", "")
        token_masked = auth_header[:20] + "..." if len(auth_header) > 20 else auth_header
        
        body = None
        if request.method in ["POST", "PUT", "PATCH"]:
            try:
                body = await request.body()
                request._body = body
            except:
                pass
        
        log_data = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "method": request.method,
            "path": request.url.path,
            "query_params": dict(request.query_params),
            "headers": dict(request.headers),
            "token": token_masked,
            "cookies": dict(request.cookies),
        }
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        log_data.update({
            "status_code": response.status_code,
            "duration": f"{process_time:.4f}s"
        })
        
        logger.info(json.dumps(log_data, indent=2))
        
        return response