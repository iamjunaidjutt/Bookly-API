from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession

from src.auth.dependencies import get_current_user_dependency, role_checker_dependency, get_session_dependency
from src.auth.utils import Role
from src.db.main import get_session
from src.db.models import User

from .schemas import ReviewCreateModel, ReviewsResponseSchema
from .service import ReviewService

review_service = ReviewService()
review_router = APIRouter()

admin_role_checker = role_checker_dependency([Role.ADMIN.value])
user_role_checker = role_checker_dependency([Role.USER.value, Role.ADMIN.value])


@review_router.get("/", response_model=ReviewsResponseSchema, dependencies=[admin_role_checker])
async def get_all_reviews(session: get_session_dependency):
    reviews = await review_service.get_all_reviews(session)

    return {"reviews": reviews, "total": len(reviews)}


@review_router.get("/{review_uid}", dependencies=[user_role_checker])
async def get_review(review_uid: str, session: get_session_dependency):
    review = await review_service.get_review(session, review_uid)

    if not review:
        raise HTTPException(
            detail="Review not found", status_code=status.HTTP_404_NOT_FOUND
        )


@review_router.post("/book/{book_uid}", dependencies=[user_role_checker], status_code=status.HTTP_201_CREATED)
async def add_review_to_books(
    book_uid: str,
    review_data: ReviewCreateModel,
    session: get_session_dependency,
    current_user: User = get_current_user_dependency,
):
    new_review = await review_service.add_review_to_book(
        session,
        current_user.email,
        book_uid,
        review_data,
    )

    return new_review


@review_router.delete(
    "/{review_uid}",
    dependencies=[user_role_checker],
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_review(
    review_uid: str,
    session: get_session_dependency,
    current_user: User = get_current_user_dependency,
):
    await review_service.delete_review_to_from_book(
        review_uid=review_uid, user_email=current_user.email, session=session
    )

    return None