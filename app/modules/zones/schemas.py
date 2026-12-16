
from pydantic import BaseModel, Field, ConfigDict


class ZoneBase(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    code_postal: str = Field(min_length=1, max_length=10)


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(BaseModel):
    nom: str | None = Field(
        default=None, min_length=1, max_length=100
    )
    code_postal: str | None = Field(
        default=None, min_length=1, max_length=10
    )


class ZoneResponse(ZoneBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
