from fastapi import FastAPI, status, Depends , HTTPException
from fastapi import APIRouter
from .. import schemas, models
from sqlalchemy.orm import Session
from ..database import get_db
from typing import List
from datetime import datetime
from ..repository import user
from event.repository.authentication import is_authorized_for


router = APIRouter(
    prefix="/user",
    tags=["User Operations"]
)

@router.get("/events", response_model=List[schemas.Event])
def get_events(
    search: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    min_capacity: int | None = None,
    max_capacity: int | None = None,
    is_active: bool | None = None,  
    user_db: Session = Depends(is_authorized_for(["USER", "USER"]))
):
    _, db = user_db
    return user.get_events(search, start_date, end_date, min_capacity, max_capacity, is_active, db)


@router.post("/bookings" )
def book_event(req : schemas.Booking, user_db : is_authorized_for(["USER", "USER"])):
    # book_event = models.Booking(event_id=req.event_id,
    #                             booking_date=req.booking_date)
    # db.add(book_event)
    # db.commit()
    # db.refresh(book_event)
    # return book_event
    _ , db = user_db
    return user.book(req, db)

@router.delete("/bookings/{id}" ,status_code=status.HTTP_204_NO_CONTENT)
def cancel_bookings(id: int , user_db : is_authorized_for(["USER", "USER"])):
    _ , db = user_db
    return user.cancel(id, db)

@router.get("/booking-history" )
def booking_history(user_db : is_authorized_for(["USER", "USER"])):
    _ , db = user_db
    return user.history(db)
