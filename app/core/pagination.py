
from math import ceil
from typing import Collection, Generic, TypeVar

from pydantic import BaseModel
from fastapi import Query

from app.core.exceptions import BusinessRuleException


T = TypeVar("T")


class PageResponse(BaseModel, Generic[T]):

    items: list[T]
    total: int
    page: int
    size: int
    pages: int


class PaginationParams:

    def __init__(
        self,
        page: int = Query(1, ge=1),
        size: int = Query(10, ge=1, le=100),
        sort: str = Query("id")
    ):
        self.page = page
        self.size = size
        self.sort = sort


def validate_pagination(
    page: int, size: int, sort: str, sort_fields: Collection[str]
) -> None:
    if page < 1 or not 1 <= size <= 100:
        raise BusinessRuleException("Paramètres de pagination invalides")
    if sort.removeprefix("-") not in sort_fields:
        raise BusinessRuleException("Champ de tri invalide")


def paginate(
    items: list[T],
    total: int,
    page: int,
    size: int
) -> PageResponse[T]:

    return PageResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=ceil(total / size)
    )
