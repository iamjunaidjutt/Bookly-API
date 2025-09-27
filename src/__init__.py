from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.books.routes import book_router
from src.auth.routes import user_router, auth_router
from src.db.main import init_db, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await engine.dispose()
    print("server is stopping")
    
version = "v1"

app = FastAPI(
    title="FastAPI Bookly",
    lifespan=lifespan,
    version=version,
    description="A simple FastAPI application for managing books and blog posts.",
    contact={
        "name": "iamjunaidjutt",
        "email": "info.iamjunaidjutt@gmail.com"
    }
)



app.include_router(book_router, prefix=f"/api/{version}/books", tags=["books"])
app.include_router(auth_router, prefix=f"/api/{version}/auth", tags=["auth"])
app.include_router(user_router, prefix=f"/api/{version}/users", tags=["users"])
