from fastapi import APIRouter, Depends, Response

from app.core.exception_handlers import error_responses
from app.core.pagination import PageResponse, PaginationParams
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurResponse,
    LivreurUpdate,
)
from app.modules.livreurs.service import LivreurService


router = APIRouter(
    prefix="/livreurs",
    tags=["Livreurs"],
    responses=error_responses(422, 500)
)


@router.post(
    "", response_model=LivreurResponse, status_code=201, responses=error_responses(404)
)
def create_livreur(
    data: LivreurCreate,
    service: LivreurService = Depends(get_livreur_service)
):
    return service.create(data)


@router.get("", response_model=PageResponse[LivreurResponse])
def get_livreurs(
    pagination: PaginationParams = Depends(),
    q: str | None = None,
    service: LivreurService = Depends(get_livreur_service)
):
    return service.get_all(pagination.page, pagination.size, q, pagination.sort)


@router.get("/{id}", response_model=LivreurResponse, responses=error_responses(404))
def get_livreur(id: int, service: LivreurService = Depends(get_livreur_service)):
    return service.get_by_id(id)


@router.patch("/{id}", response_model=LivreurResponse, responses=error_responses(404, 409))
def update_livreur(
    id: int,
    data: LivreurUpdate,
    service: LivreurService = Depends(get_livreur_service)
):
    return service.update(id, data)


@router.delete("/{id}", status_code=204, responses=error_responses(404, 409))
def delete_livreur(id: int, service: LivreurService = Depends(get_livreur_service)):
    service.delete(id)
    return Response(status_code=204)
