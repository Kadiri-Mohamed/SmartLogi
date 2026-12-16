
from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import setup_logging

import app.modules


setup_logging()

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    debug=settings.DEBUG,
    description="SmartLogi Delivery Management System"
)


@app.get("/")
def home():
    return {
        "message": "Merhba to SmartLogi SDMS",
        "status": "running"
    }
