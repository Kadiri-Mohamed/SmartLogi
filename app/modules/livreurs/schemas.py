from pydantic import BaseModel, ConfigDict, Field


class LivreurBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    telephone: str = Field(min_length=1, max_length=20)
    vehicule: str = Field(min_length=1, max_length=100)
    id_zone: int


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    vehicule: str | None = Field(default=None, min_length=1, max_length=100)
    id_zone: int | None = None


class LivreurResponse(LivreurBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
