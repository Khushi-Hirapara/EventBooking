from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from datetime import datetime
from .. import models, schemas
from ..database import get_db

def get_events(
    search: str | None,
    start_date: datetime | None,
    end_date: datetime | None,
    min_capacity: int | None,
    max_capacity: int | None,
    is_active: bool | None,
    db: Session):
    query = db.query(models.Event)

    if search:
        query = query.filter(
            models.Event.name.ilike(f"%{search}%") |
            models.Event.description.ilike(f"%{search}%") |
            models.Event.location.ilike(f"%{search}%")
        )

    if start_date:
        query = query.filter(models.Event.start_date >= start_date)

    if end_date:
        query = query.filter(models.Event.end_date <= end_date)

    if min_capacity:
        query = query.filter(models.Event.capacity >= min_capacity)

    if max_capacity:
        query = query.filter(models.Event.capacity <= max_capacity)

    events = query.all()

    if is_active is not None:
        now = datetime.now()
        events = [
            ev for ev in events
            if (ev.end_date > now) == is_active
        ]
    result = []
    now = datetime.now()

    for ev in events:
        result.append(
            schemas.Event(
                id=ev.id,
                name=ev.name,
                description=ev.description,
                location=ev.location,
                start_date=ev.start_date,
                end_date=ev.end_date,
                capacity=ev.capacity,
                remaining_seats=ev.remaining_seats,
                is_active=ev.end_date > now 
            )
        )

    return result

def book(req : schemas.Booking, db : Session):
    event = db.query(models.Event).filter(models.Event.id == req.event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    if event.start_date > req.booking_date.replace(tzinfo=None):
        raise HTTPException(status_code=400, detail="Event has not started yet")

    if event.end_date <= req.booking_date.replace(tzinfo=None):
        raise HTTPException(status_code=400, detail="Event already ended")

    if event.remaining_seats <= 0:
        raise HTTPException(status_code=400, detail="No seats available")

    event.remaining_seats -= 1
    new_booking = models.Booking(
        event_id=req.event_id,
        booking_date=datetime.now()
    )
    db.add(event)
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return {
        "message": "Seat booked successfully",
        "booking_id": new_booking.id,
        "booking_date": new_booking.booking_date,
        "event_id": event.id,
    }


def cancel(id : int , db : Session):
    cancel_booking = db.query(models.Booking).filter(models.Booking.id == id).first()
    if not cancel_booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Booking with id {id} not found")   
    
    event = db.query(models.Event).filter(models.Event.id == cancel_booking.event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    db.delete(cancel_booking)
    event.remaining_seats += 1
    db.commit()
    return "cancellation successful"

def history(db : Session):
    bookings = db.query(models.Booking).all()

    history = []
    for b in bookings:
        history.append({
            "booking_id": b.id,
            "booking_date": b.booking_date,
            "event_id": b.event.id,
            "event_name": b.event.name,
            "event_location": b.event.location,
        })

    return history