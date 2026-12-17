from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import crud
import schemas
import security
from models import Employee

router = APIRouter(prefix="/services", tags=["Услуги (Справочник)"])


@router.get("", response_model=List[schemas.ServiceOut])
def read_services(db: Session = Depends(security.get_db)):
    # Смотреть услуги может любой (даже без токена)
    return crud.get_all_services(db)


@router.post("", response_model=schemas.ServiceOut, status_code=status.HTTP_201_CREATED)
def create_service(
    service: schemas.ServiceCreate,
    db: Session = Depends(security.get_db),
    # Создавать услуги может только админ
    current_user: Employee = Depends(security.check_role("admin")),
):
    return crud.create_service(
        db, name=service.service_name, price=service.service_price, description=service.description
    )