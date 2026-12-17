from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks  # <-- добавили BackgroundTasks
from sqlalchemy.orm import Session

import crud
import schemas
import security
from models import Employee
from message_broker import send_notification  # <-- импорт функции отправки

router = APIRouter(prefix="/employees", tags=["Сотрудники и назначения"])


# админ назначает номер сотруднику
@router.post("/{employee_id}/rooms/{room_id}", status_code=status.HTTP_200_OK)
def assign_room(
    employee_id: int,
    room_id: int,
    background_tasks: BackgroundTasks,  # специальный объект,чтобы выполнить функцию после того как ответ уйдет клиенту
    db: Session = Depends(security.get_db),
    current_user: Employee = Depends(security.check_role("admin")),
):
    # явные 404 при битых ID
    if not crud.get_employee(db, employee_id):
        raise HTTPException(status_code=404, detail="Employee not found")
    if not crud.get_room(db, room_id):
        raise HTTPException(status_code=404, detail="Room not found")

    if crud.get_employee_room_link(db, employee_id, room_id):
        return {"message": f"Номер {room_id} уже назначен сотруднику {employee_id}"}

    crud.assign_room_to_employee(db, employee_id, room_id)#если все проверки прошли то сохраняем в бд

    # <-- отправляем адресное уведомление только этой горничной
    background_tasks.add_task( #  в роли продюсера выступает апи
        send_notification, # из message_broker.py
        event_type="room_assigned",
        message_data={
            "employee_id": employee_id,   # кому именно адресовано
            "room_id": room_id,
            "message": f"Вам назначен номер {room_id}. Подготовьте его к заезду.",
        },
    )

    return {"message": f"Номер {room_id} успешно назначен сотруднику {employee_id}"}


# сотрудник смотрит свои задачи
@router.get("/{employee_id}/rooms", response_model=List[schemas.RoomOut])
def get_my_tasks(
    employee_id: int,
    db: Session = Depends(security.get_db),
    current_user: Employee = Depends(security.get_current_user),
):
    if not crud.get_employee(db, employee_id):
        raise HTTPException(status_code=404, detail="Employee not found")

    if current_user.id != employee_id and current_user.role.name != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Вы можете смотреть только свои задачи",
        )

    return crud.get_employee_rooms(db, employee_id)


# Снять назначение с сотрудника
@router.delete("/{employee_id}/rooms/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def unassign_room(
    employee_id: int,
    room_id: int,
    db: Session = Depends(security.get_db),
    current_user: Employee = Depends(security.check_role("admin")),
):
    if not crud.unassign_room_from_employee(db, employee_id, room_id):
        raise HTTPException(status_code=404, detail="Assignment not found")
    return None