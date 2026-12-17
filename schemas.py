from datetime import date
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

# === ТОКЕНЫ ===
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# === РОЛИ ===
class RoleOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

# === СОТРУДНИКИ ===
class EmployeeBase(BaseModel):
    username: str
    full_name: str
    position: str

class EmployeeCreate(EmployeeBase):
    password: str
    role_id: int = Field(gt=0)

class EmployeeOut(EmployeeBase):
    id: int
    role_id: int
    role: RoleOut
    model_config = ConfigDict(from_attributes=True)

# === ГОСТИ И ПАСПОРТА ===
class PassportBase(BaseModel):
    series: str
    number: str
    issued_by: str
    issue_date: date

class PassportCreate(PassportBase):
    pass

class PassportOut(PassportBase):
    id: int
    guest_id: int
    model_config = ConfigDict(from_attributes=True)

class GuestBase(BaseModel):
    full_name: str
    email: str
    phone: str

class GuestCreate(GuestBase):
    passport: Optional[PassportCreate] = None

class GuestUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

class GuestOut(GuestBase):
    id: int
    passport: Optional[PassportOut] = None
    model_config = ConfigDict(from_attributes=True)

# === НОМЕРА ===
class RoomBase(BaseModel):
    room_number: str
    room_type: str
    price_night: float
    capacity: int

class RoomCreate(RoomBase):
    status: str = "free"

class RoomUpdate(BaseModel):
    room_type: Optional[str] = None
    price_night: Optional[float] = None
    capacity: Optional[int] = None
    status: Optional[str] = None

class RoomOut(RoomBase):
    id: int
    status: str
    model_config = ConfigDict(from_attributes=True)

# === БРОНИРОВАНИЯ ===
class BookingBase(BaseModel):
    check_in_date: date
    check_out_date: date
    guest_id: int
    room_id: int

class BookingCreate(BookingBase):
    pass

class BookingOut(BookingBase):
    id: int
    employee_id: int
    booking_status: str
    model_config = ConfigDict(from_attributes=True)

# === УСЛУГИ ===
class ServiceBase(BaseModel):
    service_name: str
    service_price: float
    description: Optional[str] = None

class ServiceCreate(ServiceBase):
    pass

class ServiceOut(ServiceBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# === УСЛУГИ В БРОНИРОВАНИИ ===
class BookingServiceCreate(BaseModel):
    service_id: int
    quantity: int = 1

class BookingServiceOut(BaseModel):
    id: int
    booking_id: int
    service_id: int
    quantity: int
    service: ServiceOut  # подтягиваем инфу о самой услуге (название, цену)
    model_config = ConfigDict(from_attributes=True)

# === РЕКОМЕНДАЦИИ ===
class RoomRecommendationOut(BaseModel):
    room_id: int
    room_number: str
    room_type: str
    reason: str

class ServiceRecommendationOut(BaseModel):
    service_id: int
    service_name: str
    price: float
    reason: str