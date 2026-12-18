from fastapi import APIRouter, Depends, Response, UploadFile

from app.core.exception_handlers import error_responses
from app.core.pagination import PageResponse, PaginationParams
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.schemas import (
    ColisAffectation,
    ColisCreate,
    ColisFilters,
    ColisResponse,
    ColisStatutUpdate,
    ColisUpdate,
    HistoriqueResponse,
)
from app.modules.colis.service import ColisService


router = APIRouter(
    prefix="/colis",
    tags=["Colis"],
    responses=error_responses(422, 500)
)


@router.post(
    "", response_model=ColisResponse, status_code=201, responses=error_responses(404, 409)
)
def create_colis(
    data: ColisCreate,
    service: ColisService = Depends(get_colis_service)
):
    return service.create(data)


@router.get("", response_model=PageResponse[ColisResponse])
def get_colis(
    pagination: PaginationParams = Depends(),
    filters: ColisFilters = Depends(),
    service: ColisService = Depends(get_colis_service)
):
    return service.get_all(filters, pagination.page, pagination.size, pagination.sort)


@router.get(
    "/suivi/{numero_suivi}", response_model=ColisResponse, responses=error_responses(404)
)
def track_colis(numero_suivi: str, service: ColisService = Depends(get_colis_service)):
    return service.get_by_numero_suivi(numero_suivi)


@router.get("/{id}", response_model=ColisResponse, responses=error_responses(404))
def get_colis_by_id(id: int, service: ColisService = Depends(get_colis_service)):
    return service.get_by_id(id)


@router.patch(
    "/{id}/affectation", response_model=ColisResponse, responses=error_responses(404, 409)
)
def assign_livreur(
    id: int,
    data: ColisAffectation,
    service: ColisService = Depends(get_colis_service)
):
    """Affecter un livreur de la même zone ou envoyer id_livreur à null pour annuler."""
    return service.assign_livreur(id, data)


@router.patch(
    "/{id}/statut", response_model=ColisResponse, responses=error_responses(403, 404, 409)
)
def update_colis_status(
    id: int,
    data: ColisStatutUpdate,
    service: ColisService = Depends(get_colis_service)
):
    """Le livreur affecté peut avancer d'un seul statut à la fois."""
    return service.update_status(id, data)


@router.get(
    "/{id}/historique",
    response_model=list[HistoriqueResponse],
    responses=error_responses(404)
)
def get_colis_history(id: int, service: ColisService = Depends(get_colis_service)):
    """Événements du colis, du plus ancien au plus récent."""
    return service.get_history(id)


@router.post(
    "/{id}/preuve-livraison",
    response_model=ColisResponse,
    responses=error_responses(404, 409)
)
def upload_proof(
    id: int,
    file: UploadFile,
    service: ColisService = Depends(get_colis_service)
):
    """Joindre ou remplacer une preuve JPEG, PNG ou PDF de 5 Mo maximum en transit."""
    return service.upload_proof(id, file.file, file.content_type)


@router.patch("/{id}", response_model=ColisResponse, responses=error_responses(404, 409))
def update_colis(
    id: int,
    data: ColisUpdate,
    service: ColisService = Depends(get_colis_service)
):
    """Après la collecte, seule la priorité reste modifiable jusqu'à la livraison."""
    return service.update(id, data)


@router.delete("/{id}", status_code=204, responses=error_responses(404, 409))
def delete_colis(id: int, service: ColisService = Depends(get_colis_service)):
    """Supprimer un colis au statut CREE et son historique."""
    service.delete(id)
    return Response(status_code=204)
