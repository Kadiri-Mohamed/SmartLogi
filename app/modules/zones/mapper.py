
from app.modules.zones.models import Zone
from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse
)


class ZoneMapper:

    @staticmethod
    def to_entity(data: ZoneCreate) -> Zone:
        return Zone(**data.model_dump())

    @staticmethod
    def to_response(zone: Zone) -> ZoneResponse:
        return ZoneResponse.model_validate(zone)

    @staticmethod
    def update_entity(
        zone: Zone,
        data: ZoneUpdate
    ) -> Zone:

        updates = data.model_dump(exclude_unset=True)

        for key, value in updates.items():
            setattr(zone, key, value)

        return zone
