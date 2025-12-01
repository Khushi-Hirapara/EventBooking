from fastapi import FastAPI
from .models import Base
from .database import engine
from event.routers import admin, authentication, user 

app = FastAPI()
Base.metadata.create_all(bind=engine)

app.include_router(admin.router)
app.include_router(user.router)
app.include_router(authentication.router)

# @app.post("/events", status_code=status.HTTP_201_CREATED, tags=["Event Management"])
# def create_event(req: schemas.Event, db: Session = Depends(get_db)):
    
#     new_event = models.Event(name=req.name,
#                             description=req.description,
#                             location=req.location,
#                             start_date=req.start_date,
#                             end_date=req.end_date,
#                             capacity=req.capacity,
#                             remaining_seats=req.capacity, 
#                             # user_id=1   
#                             )
#     db.add(new_event)
#     db.commit()
#     db.refresh(new_event)
#     return new_event


# @app.get("/events", tags=["Event Management"])
# def all_events(db: Session = Depends(get_db)):
#     events = db.query(models.Event).all()

#     return events

# @app.get("/events/{id}", tags=["Event Management"])
# def show_event(id:int , db: Session = Depends(get_db)):
#     event  = db.query(models.Event).filter(models.Event.id == id).first()
#     if not event:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
#                             detail=f"Event with id {id} not found")
#     return event

# @app.put("/events/{id}", tags=["Event Management"])
# def update_event(id:int, req:schemas.Event, db: Session = Depends(get_db)):
#     event = db.query(models.Event).filter(models.Event.id == id)
#     if not event.first():
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
#                             detail=f"Event with id {id} not found")
#     event.update({
#         models.Event.name: req.name,
#         models.Event.description: req.description,
#         models.Event.location: req.location,
#         models.Event.start_date: req.start_date,
#         models.Event.end_date: req.end_date,
#         models.Event.capacity: req.capacity,
#         models.Event.remaining_seats: req.capacity  
#     })
#     db.commit()
#     return event.first()

# @app.delete("/events/{event_id}" ,tags=["Event Management"])
# def delete_event(id: int , db: Session = Depends(get_db)):
#     event = db.query(models.Event).filter(models.Event.id==id)
#     if not event.first():
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
#                             detail=f'Blog with the id {id} is not available')
#     event.delete(synchronize_session=False)
#     db.commit()
#     return 'done'

# @app.get("/events", response_model=List[schemas.Event], tags=["Booking Management"])
# def get_events(
#     search: str | None = None,
#     start_date: datetime | None = None,
#     end_date: datetime | None = None,
#     min_capacity: int | None = None,
#     max_capacity: int | None = None,
#     is_active: bool | None = None,  
#     db: Session = Depends(get_db)
# ):
#     query = db.query(models.Event)

#     if search:
#         query = query.filter(
#             models.Event.name.ilike(f"%{search}%") |
#             models.Event.description.ilike(f"%{search}%") |
#             models.Event.location.ilike(f"%{search}%")
#         )

#     if start_date:
#         query = query.filter(models.Event.start_date >= start_date)

#     if end_date:
#         query = query.filter(models.Event.end_date <= end_date)

#     if min_capacity:
#         query = query.filter(models.Event.capacity >= min_capacity)

#     if max_capacity:
#         query = query.filter(models.Event.capacity <= max_capacity)

#     events = query.all()

#     if is_active is not None:
#         now = datetime.now()
#         events = [
#             ev for ev in events
#             if (ev.end_date > now) == is_active
#         ]
#     result = []
#     now = datetime.now()

#     for ev in events:
#         result.append(
#             schemas.Event(
#                 id=ev.id,
#                 name=ev.name,
#                 description=ev.description,
#                 location=ev.location,
#                 start_date=ev.start_date,
#                 end_date=ev.end_date,
#                 capacity=ev.capacity,
#                 remaining_seats=ev.remaining_seats,
#                 is_active=ev.end_date > now 
#             )
#         )

#     return result


# @app.post("/bookings" , tags=["Booking Management"])
# def book_event(req : schemas.Booking, db: Session = Depends(get_db)):
#     # book_event = models.Booking(event_id=req.event_id,
#     #                             booking_date=req.booking_date)
#     # db.add(book_event)
#     # db.commit()
#     # db.refresh(book_event)
#     # return book_event
#     event = db.query(models.Event).filter(models.Event.id == req.event_id).first()

#     if not event:
#         raise HTTPException(status_code=404, detail="Event not found")
    
#     if event.start_date > req.booking_date.replace(tzinfo=None):
#         raise HTTPException(status_code=400, detail="Event has not started yet")

#     if event.end_date <= req.booking_date.replace(tzinfo=None):
#         raise HTTPException(status_code=400, detail="Event already ended")

#     if event.remaining_seats <= 0:
#         raise HTTPException(status_code=400, detail="No seats available")

#     event.remaining_seats -= 1
    # new_booking = models.Booking(
    #     event_id=req.event_id,
    #     booking_date=datetime.now()
    # )

#     db.add(new_booking)
#     db.commit()
#     db.refresh(new_booking)

#     return {
#         "message": "Seat booked successfully",
#         "booking_id": new_booking.id,
#         "booking_date": new_booking.booking_date,
#         "event_id": event.id,
#     }


# @app.delete("/bookings/{id}" ,status_code=status.HTTP_204_NO_CONTENT, tags=["Booking Management"])
# def cancel_bookings(id: int , db: Session = Depends(get_db)):
#     cancel_booking = db.query(models.Booking).filter(models.Booking.id == id)
#     if not cancel_booking.first():
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
#                             detail=f"Booking with id {id} not found")   
#     cancel_booking.delete(synchronize_session=False)
#     db.commit()
#     return "cancellation successful"

# @app.get("/booking-history" , tags=["Booking Management"])
# def booking_history(db: Session = Depends(get_db)):
#     bookings = db.query(models.Booking).all()

#     history = []
#     for b in bookings:
#         history.append({
#             "booking_id": b.id,
#             "booking_date": b.booking_date,
#             "event_id": b.event.id,
#             "event_name": b.event.name,
#             "event_location": b.event.location,
#         })

#     return history
