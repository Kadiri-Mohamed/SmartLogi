
import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel

from app.core.exceptions import SDMSException


logger = logging.getLogger(__name__)


class ErrorResponse(BaseModel):
    code: str
    message: str
    status: int
    details: list[dict] | None = None


def error_responses(*statuses: int) -> dict:
    """Décrit dans OpenAPI les réponses des handlers ci-dessous."""
    descriptions = {
        403: "Opération interdite pour ce livreur",
        404: "Ressource introuvable",
        409: "Doublon ou conflit avec des données existantes",
        422: "Données invalides ou règle métier non respectée",
        500: "Erreur interne du serveur",
    }
    return {
        status: {"model": ErrorResponse, "description": descriptions[status]}
        for status in statuses
    }


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(SDMSException)
    async def business_exception_handler(
        request: Request,
        exc: SDMSException
    ):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": exc.code,
                "message": exc.message,
                "status": exc.status_code
            }
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError
    ):
        return JSONResponse(
            status_code=422,
            content={
                "code": "VALIDATION_ERROR",
                "message": "Données invalides",
                "status": 422,
                "details": jsonable_encoder(exc.errors())
            }
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(
        request: Request,
        exc: Exception
    ):
        logger.error(
            "Erreur technique inattendue",
            exc_info=exc
        )

        return JSONResponse(
            status_code=500,
            content={
                "code": "INTERNAL_SERVER_ERROR",
                "message": "Une erreur interne est survenue",
                "status": 500
            }
        )
