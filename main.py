from typing import Annotated

from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title="Rent a Room API",
    description="Book a stay in a house or room",
    version="1.0.0",
    contact={"name": "Emre Demirbas", "email": "emredemirbas09@gmail.com"},
)

apartment = {
    "id": 1,
    "name": "Sunny 2-bedroom apartment",
    "price_per_night": 200,
    "bedrooms": 2,
    "bathrooms": 1.5,
}

house = {
    "id": 2,
    "name": "Cozy 3-bedroom house",
    "price_per_night": 350,
    "bedrooms": 3,
    "bathrooms": 2.5,
}

studio = {
    "id": 3,
    "name": "Modern studio near museum",
    "price_per_night": 150,
    "bedrooms": 2,
    "bathrooms": 1,
}

app.mount("/assets", StaticFiles(directory="assets"), name="assets")


@app.get("/", status_code=status.HTTP_200_OK)  # root route
def root():
    return {"message": "Welcome to Rent a Room"}


@app.get("/rooms", status_code=status.HTTP_200_OK)
def get_rooms(max_price: int | None = None, search: str | None = None):
    results = [apartment, house, studio]

    if max_price:
        results = [room for room in results if room["price_per_night"] <= max_price]

    if search:
        results = [room for room in results if search.lower() in room["name"].lower()]

    return results


@app.get("/rooms/{room_id}", status_code=status.HTTP_200_OK)
def get_room(room_id: int):
    for room in [apartment, house, studio]:
        if room["id"] == room_id:
            return room

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found.")
