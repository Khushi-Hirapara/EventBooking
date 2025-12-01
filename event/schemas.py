from pydantic import BaseModel
from datetime import datetime

class EventBase(BaseModel):
    name: str
    description: str | None = None
    location: str | None = None
    start_date: datetime
    end_date: datetime
    capacity: int | None = None
    remaining_seats: int | None = None


class Event(EventBase):
    # id: int
    # is_active: bool
    class Config:
        orm_mode = True


class Booking(BaseModel):
    event_id: int
    booking_date: datetime

    class Config:
        orm_mode = True


class UserBase(BaseModel):
    name: str
    email: str


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str

    class Config:
        orm_mode = True


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
