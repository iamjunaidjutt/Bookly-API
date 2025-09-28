from typing import List

from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession


from src.auth.dependencies import role_checker_dependency, get_session_dependency
from src.auth.utils import Role
from src.books.schemas import BookDetailModel

from .schemas import TagAddModel, TagCreateModel, TagModel, TagResponseModel
from .service import TagService

tags_router = APIRouter()
tag_service = TagService()
user_role_checker = role_checker_dependency([Role.USER.value, Role.ADMIN.value])


@tags_router.get("/", response_model=TagResponseModel, dependencies=[user_role_checker])
async def get_all_tags(session: get_session_dependency) -> TagResponseModel:
    tags = await tag_service.get_tags(session)

    return {"tags": tags, "total": len(tags)}


@tags_router.post(
    "/",
    response_model=TagModel,
    status_code=status.HTTP_201_CREATED,
    dependencies=[user_role_checker],
)
async def add_tag(
    tag_data: TagCreateModel, session: get_session_dependency
) -> TagModel:

    tag_added = await tag_service.add_tag(session, tag_data)

    return tag_added


@tags_router.post(
    "/book/{book_uid}/tags", response_model=BookDetailModel, dependencies=[user_role_checker]
)
async def add_tags_to_book(
    session: get_session_dependency, book_uid: str, tag_data: TagAddModel
) -> BookDetailModel:

    book_with_tag = await tag_service.add_tags_to_book(
        session, book_uid, tag_data
    )

    return book_with_tag


@tags_router.put(
    "/{tag_uid}", response_model=TagModel, dependencies=[user_role_checker]
)
async def update_tag(
    tag_uid: str,
    tag_update_data: TagCreateModel,
    session: get_session_dependency,
) -> TagModel:
    updated_tag = await tag_service.update_tag(session, tag_uid, tag_update_data)

    return updated_tag


@tags_router.delete(
    "/{tag_uid}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[user_role_checker],
)
async def delete_tag(
    tag_uid: str, session: get_session_dependency
) -> None:
    await tag_service.delete_tag(session, tag_uid)

    return None