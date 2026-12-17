
from math import ceil
from typing import Generic, TypeVar

from pydantic import BaseModel
from fastapi import Query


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
