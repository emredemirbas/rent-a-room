from sqlmodel import Field, SQLModel


class RoomBase(SQLModel):
    name: str = Field()
    price_per_night: int = Field()
    bedrooms: float = Field(multiple_of=0.5)
    bathrooms: float = Field(multiple_of=0.5)


class Room(RoomBase, table=True):
    __tablename__: str = "rooms"

    id: int | None = Field(default=None, primary_key=True)


class RoomPublic(RoomBase):
    id: int


class RoomPatch(SQLModel):
    name: str | None = None
    price_per_night: int | None = None
    bedrooms: float | None = None
    bathrooms: float | None = None


class RoomPut(SQLModel):
    name: str
    price_per_night: int
    bedrooms: float
    bathrooms: float
