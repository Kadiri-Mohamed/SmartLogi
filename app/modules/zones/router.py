
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.service import ZoneService
from app.modules.zones.service_impl import ZoneServiceImpl
from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)


router = APIRouter(
    prefix="/zones",
    tags=["Zones"]
)


def get_zone_service(
    db: Session = Depends(get_db)
) -> ZoneService:
    return ZoneServiceImpl(ZoneRepository(db), db)


@router.post("", response_model=ZoneResponse, status_code=201)
def create_zone(
    data: ZoneCreate,
    service: ZoneService = Depends(get_zone_service)
):
    return service.create(data)


@router.get("")
def get_zones(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    q: str | None = None,
    service: ZoneService = Depends(get_zone_service)
):
    return service.get_all(page, size, q)


@router.get("/{id}", response_model=ZoneResponse)
def get_zone(
    id: int,
    service: ZoneService = Depends(get_zone_service)
):
    return service.get_by_id(id)


@router.patch("/{id}", response_model=ZoneResponse)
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
