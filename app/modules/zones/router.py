
from fastapi import APIRouter, Depends, Response

from app.core.pagination import (
    PaginationParams,
    PageResponse
)

from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.service import ZoneService

from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)


router = APIRouter(
    prefix="/zones",
    tags=["Zones"]
)


@router.post(
    "",
    response_model=ZoneResponse,
    status_code=201
)
def create_zone(
    data: ZoneCreate,
    service: ZoneService = Depends(get_zone_service)
):
    return service.create(data)


@router.get(
    "",
    response_model=PageResponse[ZoneResponse]
)
def get_zones(
    pagination: PaginationParams = Depends(),
    q: str | None = None,
    service: ZoneService = Depends(get_zone_service)
):
    return service.get_all(
        page=pagination.page,
        size=pagination.size,
        q=q,
        sort=pagination.sort
    )


@router.get(
    "/{id}",
    response_model=ZoneResponse
)
def get_zone(
    id: int,
    service: ZoneService = Depends(get_zone_service)
):
    return service.get_by_id(id)


@router.patch(
    "/{id}",
    response_model=ZoneResponse
)
def update_zone(
    id: int,
    data: ZoneUpdate,
    service: ZoneService = Depends(get_zone_service)
):
    return service.update(id, data)


@router.delete("/{id}", status_code=204)
def delete_zone(
    id: int,
    service: ZoneService = Depends(get_zone_service)
):
    service.delete(id)

    return Response(status_code=204)
