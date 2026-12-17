from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import crud
import schemas
import security
from models import Employee

router = APIRouter(prefix="/bookings", tags=["Бронирования"])


# 1. Список всех броней (Только admin/reception)
@router.get("", response_model=List[schemas.BookingOut])
def read_bookings(
        db: Session = Depends(security.get_db),
        current_user: Employee = Depends(security.check_role("reception")),
):
    return crud.get_all_bookings(db)


# 2. Конкретная бронь по ID (Только admin/reception)
@router.get("/{booking_id}", response_model=schemas.BookingOut)
def read_booking_by_id(
        booking_id: int,
        db: Session = Depends(security.get_db),
        current_user: Employee = Depends(security.check_role("reception")),
):
    booking = crud.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    return booking


# 3. Создание брони (Только admin/reception)
@router.post("", response_model=schemas.BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(
        booking: schemas.BookingCreate,
        db: Session = Depends(security.get_db),
        current_user: Employee = Depends(security.check_role("reception")),
):
    if not crud.get_guest(db, booking.guest_id):
        raise HTTPException(status_code=404, detail="Guest not found")
    if not crud.get_room(db, booking.room_id):
        raise HTTPException(status_code=404, detail="Room not found")

    return crud.create_booking(
        db,
        guest_id=booking.guest_id,
        room_id=booking.room_id,
        employee_id=current_user.id,
        check_in=booking.check_in_date,
        check_out=booking.check_out_date,
    )


# 4. Удаление брони (Только admin/reception)
@router.delete("/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_booking(
        booking_id: int,
        db: Session = Depends(security.get_db),
        current_user: Employee = Depends(security.check_role("reception")),
):
    if not crud.delete_booking(db, booking_id):
        raise HTTPException(status_code=404, detail="Booking not found")
    return None


# ==================== УСЛУГИ В БРОНЯХ ====================

# 5. Услуги конкретной брони (Только admin/reception)
@router.get("/{booking_id}/services", response_model=List[schemas.BookingServiceOut])
def get_booking_services(
        booking_id: int,
        db: Session = Depends(security.get_db),
        current_user: Employee = Depends(security.check_role("reception")),
):
    if not crud.get_booking(db, booking_id):
        raise HTTPException(status_code=404, detail="Booking not found")
    return crud.get_booking_services(db, booking_id)


# 6. Добавить услугу в бронь (Только admin/reception)
@router.post("/{booking_id}/services", response_model=schemas.BookingServiceOut, status_code=status.HTTP_201_CREATED)
def add_service_to_booking(
        booking_id: int,
        bs_data: schemas.BookingServiceCreate,
        db: Session = Depends(security.get_db),
        current_user: Employee = Depends(security.check_role("reception")),
):
    if not crud.get_booking(db, booking_id):
        raise HTTPException(status_code=404, detail="Booking not found")

    service = crud.get_all_services(db)
    if not any(s.id == bs_data.service_id for s in service):
        raise HTTPException(status_code=404, detail="Service not found")

    return crud.add_service_to_booking(
        db, booking_id=booking_id, service_id=bs_data.service_id, quantity=bs_data.quantity
    )


# 7. Удалить услугу из брони (Только admin/reception)
@router.delete("/{booking_id}/services/{bs_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_service_from_booking(
        booking_id: int,
        bs_id: int,
        db: Session = Depends(security.get_db),
        current_user: Employee = Depends(security.check_role("reception")),
):
    if not crud.remove_service_from_booking(db, bs_id):
        raise HTTPException(status_code=404, detail="Booking service not found")
    return None

