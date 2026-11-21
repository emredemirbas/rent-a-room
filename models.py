from sqlmodel import Field, SQLModel


# table=True tells SQLModel that this Python class shows a real SQL table.
class Room(SQLModel, table=True):
    __tablename__: str = "rooms"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field()
    price_per_night: int = Field()
    bedrooms: float = Field(multiple_of=0.5)
    bathrooms: float = Field(multiple_of=0.5)
