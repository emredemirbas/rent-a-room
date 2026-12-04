# Rent a Room API

An async room booking REST API built with **FastAPI**, **SQLModel**, **SQLAlchemy**, and **Pydantic**. Manage rooms, register guests, create bookings, and explore relational queries through an interactive API.

Developed while following a FastAPI masterclass, this learning project focuses on typed request and response models, dependency injection, asynchronous database access, and relationships between users, rooms, and bookings.

## Technology stack

| Technology | Role in the project |
| --- | --- |
| Python 3.14+ | Type annotations and async application code |
| FastAPI | API routing, dependency injection, and generated OpenAPI documentation |
| SQLModel | Database models and typed API schemas |
| SQLAlchemy | Async engine, relationship loading, joins, subqueries, and aggregations |
| Pydantic | Request validation, response serialization, and email and phone validation |
| SQLite + aiosqlite | Local persistence with async database access and foreign key enforcement |
| uv | Dependency management and reproducible installation from the lockfile |
| Ruff | Import sorting checks |
| MySQL | Separate schema, mock data, and SQL practice queries |

## Features

- Create, list, update, and delete rooms.
- Filter rooms by price and name, with limit and offset pagination.
- Register users and retrieve their booking history and distinct booked rooms.
- Create bookings for existing users and rooms.
- Fetch booking details with related room and user information.
- List rooms with bookings, rooms without bookings, and booking counts per room.
- Find rooms with bookings fully contained within a date range.
- Preserve booking history when a room is deleted using `ON DELETE SET NULL`.
- Explore endpoints through Swagger UI and ReDoc.

## Run locally

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run:

```bash
git clone https://github.com/emredemirbas/rent-a-room.git
cd rent-a-room
uv sync --locked
uv run fastapi dev main.py
```

The project requires Python 3.14 or newer. If needed, install it with `uv python install 3.14` before syncing dependencies.

Open:

- [Swagger UI](http://127.0.0.1:8000/docs)
- [ReDoc](http://127.0.0.1:8000/redoc)
- [OpenAPI schema](http://127.0.0.1:8000/openapi.json)

Run commands from the repository root. Startup creates the SQLite database, `database.db`, and any missing tables. No separate database server or environment variables are required for the API.

## Try the API

On a fresh database, create a user and a room before creating a booking. Use the IDs returned by the first two requests in the booking payload.

```bash
# Create a guest.
curl -X POST http://127.0.0.1:8000/users/ \
  -H 'Content-Type: application/json' \
  -d '{"name":"Deniz Yilmaz","email":"deniz@example.com","phone":"+12025550101"}'

# Create a room.
curl -X POST http://127.0.0.1:8000/rooms/ \
  -H 'Content-Type: application/json' \
  -d '{"name":"Sunny Studio","price_per_night":80,"bedrooms":0.5,"bathrooms":1}'

# Book the room; replace the IDs if your database already contains data.
curl -X POST http://127.0.0.1:8000/bookings/ \
  -H 'Content-Type: application/json' \
  -d '{"user_id":1,"room_id":1,"check_in":"2027-01-10T15:00:00","check_out":"2027-01-13T11:00:00"}'

# View room booking counts.
curl http://127.0.0.1:8000/rooms/stats
```

`price_per_night` is stored as an integer; the API does not define a currency.

## Main endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/rooms/` | Create a room |
| `GET` | `/rooms/` | List rooms; filter with `max_price`, `search`, `limit`, and `offset` |
| `GET` | `/rooms/{room_id}` | Retrieve a room |
| `PATCH` | `/rooms/{room_id}` | Partially update a room |
| `DELETE` | `/rooms/{room_id}` | Delete a room and preserve its bookings |
| `GET` | `/rooms/booked` | List rooms with at least one booking |
| `GET` | `/rooms/unbooked` | List rooms with no bookings |
| `GET` | `/rooms/stats` | List rooms with their booking counts, including zero |
| `GET` | `/rooms/booked-between` | Filter by `start_date` and `end_date` |
| `POST` | `/users/` | Register a user |
| `GET` | `/users/{user_id}` | Retrieve a user |
| `GET` | `/users/{user_id}/bookings` | Retrieve a user's bookings |
| `GET` | `/users/{user_id}/rooms` | Retrieve the distinct rooms a user has booked |
| `POST` | `/bookings/` | Create a booking |
| `GET` | `/bookings/{booking_id}` | Retrieve a booking with room and user details |

`booked` and `unbooked` consider all booking history. `booked-between` selects bookings whose check-in is on or after `start_date` and whose check-out is on or before `end_date`; it is a containment query rather than an availability search.

## Data model

```text
users.id ──────< bookings.user_id
rooms.id ──────< bookings.room_id
```

One user can have many bookings, and one room can have many bookings. Every booking requires a user. A booking's `room_id` becomes null if its room is deleted, preserving the user's booking history. User email addresses are unique.

## Project structure

```text
app/
├── dependencies/   # Async database sessions and shared resource lookups
├── models/         # SQLModel table models and API schemas
├── routers/        # Room, user, booking, and general endpoints
├── schemas/        # Responses combining related models
└── errors.py       # Shared HTTP exceptions
assets/             # Static assets
sql/                # MySQL schema, mock data, and practice queries
main.py             # FastAPI application and startup lifecycle
pyproject.toml      # Dependencies and tool configuration
uv.lock             # Locked dependency versions
```

## MySQL practice database

The API uses SQLite. The scripts below create a separate MySQL practice database with the same three-table relationship model.

```bash
mysql -u YOUR_USER -p < sql/mysql_practice.sql
mysql -u YOUR_USER -p < sql/mysql_practice_queries.sql
```

Run the setup script once with a MySQL account permitted to create databases. It creates `rent_a_room_practice` with **6 users, 6 rooms, and 12 bookings**. The practice queries cover joins, counts, date filters, availability checks, and a room deletion rolled back in the same session.

- [Schema and mock data](sql/mysql_practice.sql)
- [Practice queries](sql/mysql_practice_queries.sql)

## Development

```bash
uv run ruff check app main.py
```

Ruff currently checks import sorting. Automated tests and database migrations have not yet been added. Tables are initialized with `SQLModel.metadata.create_all`; changes to an existing schema require a separate migration.

This is an ongoing learning project. Authentication, booking overlap prevention, and check-in/check-out ordering validation are not implemented yet.
