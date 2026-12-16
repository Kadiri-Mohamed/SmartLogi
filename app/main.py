
from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import setup_logging
from app.core.exception_handlers import register_exception_handlers
from app.modules.zones.router import router as zone_router

import app.modules


setup_logging()

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    debug=False,
    description="SmartLogi Delivery Management System"
)


register_exception_handlers(app)

app.include_router(zone_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to SmartLogi SDMS",
        "status": "running"
    }
