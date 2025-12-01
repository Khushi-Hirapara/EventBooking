from fastapi import APIRouter, status, Depends, HTTPException
from .. import schemas, models
from sqlalchemy.orm import Session

def create(req: schemas.Event , db: Session):
    new_event = models.Event(name=req.name,
                            description=req.description,
                            location=req.location,
                            start_date=req.start_date,
                            end_date=req.end_date,
                            capacity=req.capacity,
                            remaining_seats=req.remaining_seats, 
                            # user_id=1   
                            )
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return new_event

def get_event_by_id(id: int, db: Session):
    event  = db.query(models.Event).filter(models.Event.id == id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Event with id {id} not found")
    return event

def all_events(db: Session):
    events = db.query(models.Event).all()

    return events

def update(id:int , req:schemas.Event, db: Session):
    event = db.query(models.Event).filter(models.Event.id == id)
    if not event.first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Event with id {id} not found")
    event.update({
        models.Event.name: req.name,
        models.Event.description: req.description,
        models.Event.location: req.location,
        models.Event.start_date: req.start_date,
        models.Event.end_date: req.end_date,
        models.Event.capacity: req.capacity,
        models.Event.remaining_seats: req.capacity  
    })
    db.commit()
    return event.first()

def delete(id: int , db: Session):
    event = db.query(models.Event).filter(models.Event.id==id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f'Blog with the id {id} is not available')
    
    if event.bookings:
        raise HTTPException(400, "Cannot delete event with existing bookings")
    
    db.delete(event)
    db.commit()
    return 'done'