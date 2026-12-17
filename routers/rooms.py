from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import crud
import schemas
import security
from models import Employee

router = APIRouter(prefix="/rooms", tags=["Номера"])


# публичное чтение — без авторизации
@router.get("", response_model=List[schemas.RoomOut])
def read_rooms(db: Session = Depends(security.get_db)):
    return crud.get_all_rooms(db)


# создание номера — только админ
@router.post("", response_model=schemas.RoomOut, status_code=status.HTTP_201_CREATED)
def create_room(
    room: schemas.RoomCreate,
    db: Session = Depends(security.get_db),
    current_user: Employee = Depends(security.check_role("admin")),
):
    return crud.create_room(
        db,
        room_number=room.room_number,
        room_type=room.room_type,
        price_night=room.price_night,
        capacity=room.capacity,
        status=room.status,
    )


# обновление — только админ
@router.put("/{room_id}", response_model=schemas.RoomOut)
def update_room(
    room_id: int,
    room: schemas.RoomUpdate,
    db: Session = Depends(security.get_db),
    current_user: Employee = Depends(security.check_role("admin")),
):
    if not crud.get_room(db, room_id):
        raise HTTPException(status_code=404, detail="Room not found")
    return crud.update_room(db, room_id, **room.model_dump(exclude_unset=True))


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(
    room_id: int,
    db: Session = Depends(security.get_db),
    current_user: Employee = Depends(security.check_role("admin")),
):
    db_room = crud.get_room(db, room_id)
    if not db_room:
        raise HTTPException(status_code=404, detail="Room not found")
    # не даём удалить номер с бронями
    if db_room.bookings:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete room with existing bookings",
        )
    crud.delete_room(db, room_id)
    return None