
from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import setup_logging
from app.core.exception_handlers import error_responses, register_exception_handlers
from app.modules.clients.router import router as client_router
from app.modules.colis.router import router as colis_router
from app.modules.destinataires.router import router as destinataire_router
from app.modules.livreurs.router import router as livreur_router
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

app.include_router(zone_router, responses=error_responses(422, 500))
app.include_router(client_router)
app.include_router(destinataire_router)
app.include_router(livreur_router)
app.include_router(colis_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to SmartLogi SDMS",
        "status": "running"
    }
