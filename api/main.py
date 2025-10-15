import dramatiq
from dramatiq.brokers.rabbitmq import RabbitmqBroker
from api.public_router import router as public_router
from api.router import router
from exchange import initialize_exchange

# Core modules
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette_compress import CompressMiddleware
from exchange import QueueNames


# Custom middleware to add additional security headers
class CustomHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        ONE_YEAR_IN_SECONDS = 31_536_000
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-cache"
        response.headers["Pragma"] = "no-cache"
        response.headers["Strict-Transport-Security"] = f"max-age={ONE_YEAR_IN_SECONDS}; includeSubDomains"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response


# Initialize RabbitMQ broker
broker = RabbitmqBroker(url="amqp://distum:distum_pass@rabbitmq:5672/distum", confirm_delivery=True)
dramatiq.set_broker(broker)

# Initialize exchange and bindings
initialize_exchange(broker, worker_queues=[QueueNames.PARSE])

# Main App
app = FastAPI(
    title="API",
    project_id="api",
    version="1.0.0",
    description="",
    openapi_tags=[],
    debug=True,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# 10KB minimum size for compression
app.add_middleware(CompressMiddleware, zstd_level=12, brotli_quality=5, gzip_level=6, minimum_size=10 * 1024)
app.add_middleware(CustomHeadersMiddleware)

# Public endpoints (health-check, version)
app.include_router(public_router)

# All other routers, with versioned API
app.include_router(router, prefix="/api/v1")
