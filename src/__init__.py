from fastapi import FastAPI
from src.books.routes import book_router
from src.auth.routes import user_router, auth_router
from src.errors import register_error_handlers
from src.middleware import register_middleware
from src.reviews.routes import review_router
from src.tags.routes import tags_router


version = "v1"

app = FastAPI(
    title="Bookly API",
    version=version,
    description="A REST API for managing books, reviews, and users with authentication and role-based access control.",
    contact={
        "name": "iamjunaidjutt",
        "email": "info.iamjunaidjutt@gmail.com"
    }
)


register_error_handlers(app)
register_middleware(app)


app.include_router(book_router, prefix=f"/api/{version}/books", tags=["books"])
app.include_router(auth_router, prefix=f"/api/{version}/auth", tags=["auth"])
app.include_router(user_router, prefix=f"/api/{version}/users", tags=["users"])
app.include_router(review_router, prefix=f"/api/{version}/reviews", tags=["reviews"])
app.include_router(tags_router, prefix=f"/api/{version}/tags", tags=["tags"])
