from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import (
    Guest, Passport, Room, Employee, Booking,
    Service, BookingService, Role, EmployeeRoom,
)

# ==================== GUEST ====================
def create_guest(db: Session, full_name: str, email: str, phone: str) -> Guest:
    guest = Guest(full_name=full_name, email=email, phone=phone)
    db.add(guest)
    db.commit()
    db.refresh(guest)
    return guest

def get_guest(db: Session, guest_id: int) -> Guest | None:
    return db.get(Guest, guest_id)

def get_all_guests(db: Session) -> list[Guest]:
    return list(db.scalars(select(Guest)))

def update_guest(db: Session, guest_id: int, **kwargs) -> Guest | None:
    guest = get_guest(db, guest_id)
    if not guest:
        return None
    for key, value in kwargs.items():
        setattr(guest, key, value)
    db.commit()
    db.refresh(guest)
    return guest

def delete_guest(db: Session, guest_id: int) -> bool:
    guest = get_guest(db, guest_id)
    if not guest:
        return False
    db.delete(guest)
    db.commit()
    return True

# ==================== PASSPORT ====================
def create_passport(db: Session, guest_id: int, series: str, number: str,
                    issued_by: str, issue_date: date) -> Passport:
    passport = Passport(
        guest_id=guest_id, series=series, number=number,
        issued_by=issued_by, issue_date=issue_date,
    )
    db.add(passport)
    db.commit()
    db.refresh(passport)
    return passport

def get_passport_by_guest(db: Session, guest_id: int) -> Passport | None:
    stmt = select(Passport).where(Passport.guest_id == guest_id)
    return db.scalars(stmt).first()

# ==================== ROOM ====================
def create_room(db: Session, room_number: str, room_type: str,
                price_night: float, capacity: int,
                status: str = "free") -> Room:
    room = Room(
        room_number=room_number, room_type=room_type,
        price_night=price_night, capacity=capacity, status=status,
    )
    db.add(room)
    db.commit()
    db.refresh(room)
    return room

def get_room(db: Session, room_id: int) -> Room | None:
    return db.get(Room, room_id)

def get_all_rooms(db: Session) -> list[Room]:
    return list(db.scalars(select(Room)))

def update_room(db: Session, room_id: int, **kwargs) -> Room | None:
    room = get_room(db, room_id)
    if not room:
        return None
    for key, value in kwargs.items():
        setattr(room, key, value)
    db.commit()
    db.refresh(room)
    return room

def update_room_status(db: Session, room_id: int, status: str) -> Room | None:
    return update_room(db, room_id, status=status)

def delete_room(db: Session, room_id: int) -> bool:
    room = get_room(db, room_id)
    if not room:
        return False
    db.delete(room)
    db.commit()
    return True

# ==================== ROLE ====================
def create_role(db: Session, name: str, description: str = "") -> Role:
    role = Role(name=name, description=description)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role

def get_role(db: Session, role_id: int) -> Role | None:
    return db.get(Role, role_id)

def get_role_by_name(db: Session, name: str) -> Role | None:
    stmt = select(Role).where(Role.name == name)
    return db.scalars(stmt).first()

def get_all_roles(db: Session) -> list[Role]:
    return list(db.scalars(select(Role)))

# ==================== EMPLOYEE ====================
def create_employee(db: Session, username: str, full_name: str,
                    position: str, role_id: int, hashed_password: str) -> Employee:
    employee = Employee(
        username=username, full_name=full_name,
        position=position, role_id=role_id, hashed_password=hashed_password,
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee

def get_employee(db: Session, employee_id: int) -> Employee | None:
    return db.get(Employee, employee_id)

def get_all_employees(db: Session) -> list[Employee]:
    return list(db.scalars(select(Employee)))

def get_employee_by_username(db: Session, username: str) -> Employee | None:
    stmt = select(Employee).where(Employee.username == username)
    return db.scalars(stmt).first()

# ==================== SERVICE ====================
def create_service(db: Session, name: str, price: float,
                   description: str = "") -> Service:
    service = Service(
        service_name=name, service_price=price, description=description,
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    return service

def get_all_services(db: Session) -> list[Service]:
    return list(db.scalars(select(Service)))

# ==================== BOOKING ====================
def create_booking(db: Session, guest_id: int, room_id: int,
                   employee_id: int, check_in: date,
                   check_out: date) -> Booking:
    booking = Booking(
        guest_id=guest_id, room_id=room_id, employee_id=employee_id,
        check_in_date=check_in, check_out_date=check_out,
        booking_status="created",
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking

def get_booking(db: Session, booking_id: int) -> Booking | None:
    return db.get(Booking, booking_id)

def get_all_bookings(db: Session) -> list[Booking]:
    return list(db.scalars(select(Booking)))

def get_bookings_by_guest(db: Session, guest_id: int) -> list[Booking]:
    stmt = select(Booking).where(Booking.guest_id == guest_id)
    return list(db.scalars(stmt))

def get_bookings_by_employee(db: Session, employee_id: int) -> list[Booking]:
    stmt = select(Booking).where(Booking.employee_id == employee_id)
    return list(db.scalars(stmt))

def update_booking_status(db: Session, booking_id: int,
                          status: str) -> Booking | None:
    booking = get_booking(db, booking_id)
    if not booking:
        return None
    booking.booking_status = status
    db.commit()
    db.refresh(booking)
    return booking

def delete_booking(db: Session, booking_id: int) -> bool:
    booking = get_booking(db, booking_id)
    if not booking:
        return False
    db.delete(booking)
    db.commit()
    return True

# ==================== BOOKING_SERVICE ====================
def add_service_to_booking(db: Session, booking_id: int,
                           service_id: int, quantity: int = 1) -> BookingService:
    bs = BookingService(
        booking_id=booking_id, service_id=service_id, quantity=quantity,
    )
    db.add(bs)
    db.commit()
    db.refresh(bs)
    return bs

def get_booking_services(db: Session, booking_id: int) -> list[BookingService]:
    stmt = select(BookingService).where(BookingService.booking_id == booking_id)
    return list(db.scalars(stmt))

def remove_service_from_booking(db: Session, bs_id: int) -> bool:
    bs = db.get(BookingService, bs_id)
    if not bs:
        return False
    db.delete(bs)
    db.commit()
    return True

# ==================== EMPLOYEE_ROOM ====================
def get_employee_room_link(db: Session, employee_id: int,
                           room_id: int) -> EmployeeRoom | None:
    return db.get(EmployeeRoom, (employee_id, room_id))

def assign_room_to_employee(db: Session, employee_id: int,
                            room_id: int) -> EmployeeRoom:
    link = EmployeeRoom(employee_id=employee_id, room_id=room_id)
    db.add(link)
    db.commit()
    return link

def get_employee_rooms(db: Session, employee_id: int) -> list[Room]:
    employee = get_employee(db, employee_id)
    return employee.rooms if employee else []

def unassign_room_from_employee(db: Session, employee_id: int,
                                room_id: int) -> bool:
    stmt = select(EmployeeRoom).where(
        EmployeeRoom.employee_id == employee_id,
        EmployeeRoom.room_id == room_id,
    )
    link = db.scalars(stmt).first()
    if not link:
        return False
    db.delete(link)
    db.commit()
    return True

def get_employees_for_guest(db: Session, guest_id: int) -> list[Employee]:
    stmt = (
        select(Employee)
        .select_from(Employee)
        .join(EmployeeRoom, EmployeeRoom.employee_id == Employee.id)
        .join(Room, Room.id == EmployeeRoom.room_id)
        .join(Booking, Booking.room_id == Room.id)
        .where(Booking.guest_id == guest_id)
        .distinct()
        .order_by(Employee.full_name)
    )
    return list(db.execute(stmt).scalars().all())

def get_employees_for_guestORM(db: Session, guest_id: int) -> list[Employee]:
    guest = db.get(Guest, guest_id)
    if not guest:
        return []
    employees = set()
    for booking in guest.bookings:
        for employee in booking.room.employees:
            employees.add(employee)
    return list(employees)