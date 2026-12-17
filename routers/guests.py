from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import crud
import schemas
import security
from models import Employee
import recommendation_client
from fastapi.responses import StreamingResponse
import json, grpc

router = APIRouter(prefix="/guests", tags=["Гости"])


@router.get("", response_model=List[schemas.GuestOut])
def read_guests(
    db: Session = Depends(security.get_db),
    current_user: Employee = Depends(security.check_role("reception")),
):
    return crud.get_all_guests(db)


@router.post("", response_model=schemas.GuestOut, status_code=status.HTTP_201_CREATED)
def create_guest(
    guest: schemas.GuestCreate,
    db: Session = Depends(security.get_db),
    current_user: Employee = Depends(security.check_role("reception")),
):
    new_guest = crud.create_guest(
        db, full_name=guest.full_name, email=guest.email, phone=guest.phone
    )
    if guest.passport:
        crud.create_passport(
            db,
            guest_id=new_guest.id,
            series=guest.passport.series,
            number=guest.passport.number,
            issued_by=guest.passport.issued_by,
            issue_date=guest.passport.issue_date,
        )
        db.refresh(new_guest)
    return new_guest


@router.put("/{guest_id}", response_model=schemas.GuestOut)
def update_guest(
    guest_id: int,
    guest: schemas.GuestUpdate,
    db: Session = Depends(security.get_db),
    current_user: Employee = Depends(security.check_role("reception")),
):
    if not crud.get_guest(db, guest_id):
        raise HTTPException(status_code=404, detail="Guest not found")
    return crud.update_guest(db, guest_id, **guest.model_dump(exclude_unset=True))


@router.delete("/{guest_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_guest(
    guest_id: int,
    db: Session = Depends(security.get_db),
    current_user: Employee = Depends(security.check_role("reception")),
):
    db_guest = crud.get_guest(db, guest_id)
    if not db_guest:
        raise HTTPException(status_code=404, detail="Guest not found")
    # не даём удалить гостя с активными бронями (иначе 500 IntegrityError)
    if db_guest.bookings:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete guest with existing bookings",
        )
    crud.delete_guest(db, guest_id)
    return None


# История броней гостя
@router.get("/{guest_id}/bookings", response_model=List[schemas.BookingOut])
def get_guest_booking_history(
        guest_id: int,
        db: Session = Depends(security.get_db),
        # Смотреть историю гостя могут только ресепшн и админ
        current_user: Employee = Depends(security.check_role("reception")),
):
    # Проверяем, существует ли гость
    if not crud.get_guest(db, guest_id):
        raise HTTPException(status_code=404, detail="Guest not found")

    # Возвращаем список его броней
    return crud.get_bookings_by_guest(db, guest_id)


# Рекомендация номеров
@router.get("/{guest_id}/recommendations/rooms")
def get_guest_room_recommendations(
        guest_id: int,
        db: Session = Depends(security.get_db),
        current_user: Employee = Depends(security.check_role("reception")),
):
    if not crud.get_guest(db, guest_id):
        raise HTTPException(status_code=404, detail="Guest not found")

    def event_generator():
        try:
            for r in recommendation_client.get_room_recommendations(guest_id):
                data = {
                    "room_id": r.room_id,
                    "room_number": r.room_number,
                    "room_type": r.room_type,
                    "reason": r.reason
                }
                yield json.dumps(data, ensure_ascii=False)+'\n'
        except grpc.RpcError as e:
            yield json.dumps({'error': str(e.code())}, ensure_ascii=False)

    return StreamingResponse(event_generator(), media_type="application/x-ndjson")

# Рекомендация услуг
@router.get("/{guest_id}/recommendations/services",
            response_model=List[schemas.ServiceRecommendationOut])
def get_guest_service_recommendations(
        guest_id: int,
        db: Session = Depends(security.get_db),
        current_user: Employee = Depends(security.check_role("reception")),
):
    if not crud.get_guest(db, guest_id):
        raise HTTPException(status_code=404, detail="Guest not found")

    services = recommendation_client.get_service_recommendations(guest_id)

    if not services:
        raise HTTPException(
            status_code=404,
            detail="Нет доступных услуг для рекомендации",
        )

    return [
        schemas.ServiceRecommendationOut(
            service_id=s.service_id,
            service_name=s.service_name,
            price=s.price,
            reason=s.reason,
        ) for s in services
    ]


