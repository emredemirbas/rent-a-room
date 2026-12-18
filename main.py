from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Request
from fastapi.staticfiles import StaticFiles

from app.dependencies.database import create_db_and_tables
from app.routers import auth, bookings, general, rooms, users

openapi_tags = [
    {
        "name": "rooms",
        "description": "Operations with **rooms**",
    }
]


def log_request(request: Request):
    print(f"{request.method} / {request.url.path}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()

    yield


app = FastAPI(
    lifespan=lifespan,
    dependencies=[Depends(log_request)],
    title="Rent a Room API",
    description=(
        "Async room booking REST API built with FastAPI, SQLModel, SQLAlchemy, "
        "and Pydantic. Manage rooms, users, and bookings with SQLite persistence "
        "and relational queries."
    ),
    version="1.0.0",
    contact={"name": "Emre Demirbas", "email": "emredemirbas09@gmail.com"},
    openapi_tags=openapi_tags,
)

app.include_router(general.router)
app.include_router(rooms.router)
app.include_router(bookings.router)
app.include_router(users.router)
app.include_router(auth.router)

app.mount("/assets", StaticFiles(directory="assets"), name="assets")
