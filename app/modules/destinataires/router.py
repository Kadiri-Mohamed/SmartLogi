from fastapi import APIRouter, Depends, Response

from app.core.exception_handlers import error_responses
from app.core.pagination import PageResponse, PaginationParams
from app.modules.destinataires.dependencies import get_destinataire_service
from app.modules.destinataires.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)
from app.modules.destinataires.service import DestinataireService


router = APIRouter(
    prefix="/destinataires",
    tags=["Destinataires"],
    responses=error_responses(422, 500)
)


@router.post("", response_model=DestinataireResponse, status_code=201)
def create_destinataire(
    data: DestinataireCreate,
    service: DestinataireService = Depends(get_destinataire_service)
):
    return service.create(data)


@router.get("", response_model=PageResponse[DestinataireResponse])
def get_destinataires(
    pagination: PaginationParams = Depends(),
    q: str | None = None,
    service: DestinataireService = Depends(get_destinataire_service)
):
    return service.get_all(pagination.page, pagination.size, q, pagination.sort)


@router.get("/{id}", response_model=DestinataireResponse, responses=error_responses(404))
def get_destinataire(
    id: int, service: DestinataireService = Depends(get_destinataire_service)
):
    return service.get_by_id(id)


@router.patch("/{id}", response_model=DestinataireResponse, responses=error_responses(404))
def update_destinataire(
    id: int,
    data: DestinataireUpdate,
    service: DestinataireService = Depends(get_destinataire_service)
):
    return service.update(id, data)


@router.delete("/{id}", status_code=204, responses=error_responses(404, 409))
def delete_destinataire(
    id: int, service: DestinataireService = Depends(get_destinataire_service)
):
    service.delete(id)
    return Response(status_code=204)
