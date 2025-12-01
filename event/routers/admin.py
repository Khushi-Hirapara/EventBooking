from fastapi import APIRouter
from fastapi import status, Depends , HTTPException
from .. import schemas, models
from sqlalchemy.orm import Session
from ..database import get_db
from ..repository import admin
from event.repository.authentication import is_authorized_for
router = APIRouter(
    prefix="/admin",    
    tags=["Admin Operations"]
)

@router.post("/events", status_code=status.HTTP_201_CREATED)
def create_event(req: schemas.Event, user_db : is_authorized_for(["ADMIN", "ADMIN"])):
    _, db = user_db
    return admin.create(req, db)

@router.get("/events")
def all_events( user_db : is_authorized_for(["ADMIN", "ADMIN"])): 
    _ , db = user_db
    return admin.all_events(db)

@router.get("/events/{id}")
def show_event(id:int , user_db : is_authorized_for(["ADMIN", "ADMIN"])):
    _ , db = user_db
    return admin.get_event_by_id(id, db)

@router.put("/events/{id}")
def update_event(id:int, req:schemas.Event, user_db : is_authorized_for(["ADMIN", "ADMIN"])):
    _ , db = user_db
    return admin.update(id, req, db)

@router.delete("/events/{id}" )
def delete_event(id: int , user_db : is_authorized_for(["ADMIN", "ADMIN"])):
    _ , db = user_db
    return admin.delete(id,db)