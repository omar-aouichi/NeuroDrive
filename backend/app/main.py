from pathlib import Path

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

from app.core.config import get_settings
from app.core.database import Base, engine, repair_orphan_table_types
from app.routers import auth, bookings, cars, certifications, enterprise, payments, reviews


settings = get_settings()
health_checks_total = Counter("neurodrive_health_checks_total", "Health check requests")
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title=f"{settings.app_name} API",
    description="AI-inspired car rental marketplace API with owner certification, availability search, bookings, payments, and reviews.",
    version="1.0.0",
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")


@app.on_event("startup")
def on_startup() -> None:
    repair_orphan_table_types()
    Base.metadata.create_all(bind=engine)


@app.get("/api/health", tags=["system"])
def health() -> dict[str, str]:
    health_checks_total.inc()
    return {"status": "ok", "service": settings.app_name}


@app.get("/api/metrics", include_in_schema=False)
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


for api_prefix in ("/api", "/api/v1"):
    app.include_router(auth.router, prefix=api_prefix)
    app.include_router(certifications.router, prefix=api_prefix)
    app.include_router(cars.router, prefix=api_prefix)
    app.include_router(bookings.router, prefix=api_prefix)
    app.include_router(payments.router, prefix=api_prefix)
    app.include_router(reviews.router, prefix=api_prefix)
    app.include_router(enterprise.router, prefix=api_prefix)
