from fastapi import APIRouter, Depends, Response

from app.core.exception_handlers import error_responses
from app.core.pagination import PageResponse, PaginationParams
from app.modules.clients.dependencies import get_client_service
from app.modules.clients.schemas import ClientCreate, ClientResponse, ClientUpdate
from app.modules.clients.service import ClientService


router = APIRouter(
    prefix="/clients",
    tags=["Clients expéditeurs"],
    responses=error_responses(422, 500)
)


@router.post(
    "", response_model=ClientResponse, status_code=201, responses=error_responses(409)
)
def create_client(
    data: ClientCreate,
    service: ClientService = Depends(get_client_service)
):
    return service.create(data)


@router.get("", response_model=PageResponse[ClientResponse])
def get_clients(
    pagination: PaginationParams = Depends(),
    q: str | None = None,
    service: ClientService = Depends(get_client_service)
):
    return service.get_all(pagination.page, pagination.size, q, pagination.sort)


@router.get("/{id}", response_model=ClientResponse, responses=error_responses(404))
def get_client(id: int, service: ClientService = Depends(get_client_service)):
    return service.get_by_id(id)


@router.patch("/{id}", response_model=ClientResponse, responses=error_responses(404, 409))
def update_client(
    id: int,
    data: ClientUpdate,
    service: ClientService = Depends(get_client_service)
):
    return service.update(id, data)


@router.delete("/{id}", status_code=204, responses=error_responses(404, 409))
def delete_client(id: int, service: ClientService = Depends(get_client_service)):
    service.delete(id)
    return Response(status_code=204)
