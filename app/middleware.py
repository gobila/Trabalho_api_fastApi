import time
import uuid
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.logging_config import request_id_context

logger = logging.getLogger("app.middleware")

class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware that generates/extracts a unique Request-ID, logs all incoming 
    requests and outgoing responses, tracks performance latency, 
    and handles request correlation across log statements.
    """
    async def dispatch(self, request: Request, call_next):
        # 1. Extract or generate Request ID
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        
        # Set the request ID in ContextVar so all logger statements for this context inherit it
        token = request_id_context.set(request_id)
        
        method = request.method
        path = request.url.path
        query_params = request.url.query
        client_ip = request.client.host if request.client else "unknown"
        
        logger.info(
            "Incoming request: %s %s | Query Params: '%s' | Client IP: %s",
            method, path, query_params, client_ip
        )
        
        start_time = time.perf_counter()
        
        try:
            response = await call_next(request)
            
            # Calculate duration in milliseconds
            duration_ms = (time.perf_counter() - start_time) * 1000
            
            logger.info(
                "Request successful: %s %s | Status: %d | Duration: %.2fms",
                method, path, response.status_code, duration_ms
            )
            
            # Inject the Request ID into the response headers for client tracking
            response.headers["X-Request-ID"] = request_id
            return response
            
        except Exception as exc:
            duration_ms = (time.perf_counter() - start_time) * 1000
            logger.exception(
                "Request failed with unhandled exception: %s %s | Duration: %.2fms | Error: %s",
                method, path, duration_ms, str(exc)
            )
            raise exc
        finally:
            # Reset ContextVar to keep context clean
            request_id_context.reset(token)
