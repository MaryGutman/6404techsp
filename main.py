from database import SessionLocal, Base, engine
import crud

def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # ============================================
        # СЦЕНАРИЙ 1: Роли и сотрудники (чтение)
        # ============================================
        print("\n---- СЦЕНАРИЙ 1: Роли и сотрудники ----")

        print("Все роли:")
        for role in crud.get_all_roles(db):
            print(f"  • {role.name}: {role.description}")

        print("\nВсе сотрудники с ролями:")
        for emp in crud.get_all_employees(db):
            print(f"  • {emp.username} | {emp.full_name} | "
                  f"должность: {emp.position} | роль: {emp.role.name}")

        # ============================================
        # СЦЕНАРИЙ 2: Гости и их паспорта (1:1)
        # ============================================
        print("\n---- СЦЕНАРИЙ 2: Гости и паспорта (связь 1:1) ----")

        for g in crud.get_all_guests(db):
            passport = crud.get_passport_by_guest(db, g.id)
            passport_info = (f"{passport.series} {passport.number}, "
                             f"выдан: {passport.issued_by}") if passport else "нет"
            print(f"  • {g.full_name} | {g.email} | {g.phone}")
            print(f"    Паспорт: {passport_info}")

        # ============================================
        # СЦЕНАРИЙ 3: Номерной фонд
        # ============================================
        print("\n---- СЦЕНАРИЙ 3: Номерной фонд ----")

        for r in crud.get_all_rooms(db):
            print(f"  • Номер {r.room_number} ({r.room_type}) | "
                  f"цена: {r.price_night} руб./ночь | "
                  f"вместимость: {r.capacity} | статус: {r.status}")

        # ============================================
        # СЦЕНАРИЙ 4: Справочник услуг
        # ============================================
        print("\n---- СЦЕНАРИЙ 4: Справочник услуг ----")

        for s in crud.get_all_services(db):
            print(f"  • {s.service_name}: {s.service_price} руб. — {s.description}")

        # ============================================
        # СЦЕНАРИЙ 5: Бронирования с JOIN
        # ============================================
        print("\n---- СЦЕНАРИЙ 5: Бронирования (N:1 → Guest, Room, Employee) ----")

        for b in crud.get_all_bookings(db):
            print(f"  • Бронь #{b.id} | {b.booking_status}")
            print(f"    Гость: {b.guest.full_name}")
            print(f"    Номер: {b.room.room_number} ({b.room.room_type})")
            print(f"    Оформил: {b.employee.full_name} ({b.employee.position})")
            print(f"    Даты: {b.check_in_date} — {b.check_out_date}")

        # ============================================
        # СЦЕНАРИЙ 6: Услуги в бронировании (M:N)
        # ============================================
        print("\n---- СЦЕНАРИЙ 6: Услуги в бронировании (связь M:N) ----")

        for b in crud.get_all_bookings(db):
            services = crud.get_booking_services(db, b.id)
            if not services:
                continue
            print(f"  Бронь #{b.id} ({b.guest.full_name}):")
            total = 0
            for item in services:
                cost = item.service.service_price * item.quantity
                total += cost
                print(f"    • {item.service.service_name} x{item.quantity} "
                      f"= {cost} руб.")
            print(f"    Итого по услугам: {total} руб.")

        # ============================================
        # СЦЕНАРИЙ 7: Назначения персоналу (M:N)
        # ============================================
        print("\n---- СЦЕНАРИЙ 7: Назначения персоналу (связь M:N) ----")

        for emp in crud.get_all_employees(db):
            rooms = crud.get_employee_rooms(db, emp.id)
            if not rooms:
                continue
            print(f"  {emp.full_name} ({emp.position}):")
            for r in rooms:
                print(f"    • Номер {r.room_number} ({r.room_type}), "
                      f"статус: {r.status}")

        # ============================================
        # СЦЕНАРИЙ 8: Обновление данных (UPDATE)
        # ============================================
        print("\n---- СЦЕНАРИЙ 8: Обновление данных ----")

        rooms = crud.get_all_rooms(db)
        if rooms:
            first_room = rooms[0]
            print(f"ДО: номер {first_room.room_number} — статус '{first_room.status}'")
            crud.update_room_status(db, first_room.id, "occupied")
            updated = crud.get_room(db, first_room.id)
            print(f"ПОСЛЕ: номер {updated.room_number} — статус '{updated.status}'")

        # ============================================
        # СЦЕНАРИЙ 9: История по гостю (SELECT с фильтром)
        # ============================================
        print("\n---- СЦЕНАРИЙ 9: История бронирований гостя ----")

        guests = crud.get_all_guests(db)
        if guests:
            g = guests[0]
            bookings = crud.get_bookings_by_guest(db, g.id)
            print(f"  Гость: {g.full_name}")
            print(f"  Всего бронирований: {len(bookings)}")
            for b in bookings:
                print(f"    • Бронь #{b.id} | номер {b.room.room_number} | "
                      f"{b.check_in_date} — {b.check_out_date} | "
                      f"статус: {b.booking_status}")

        # ============================================
        # СЦЕНАРИЙ 10: Удаление данных (DELETE)
        # ============================================

        print("\n---- СЦЕНАРИЙ 10: Удаление данных ----")

        # Снимаем последнее назначение с сотрудника
        for emp in crud.get_all_employees(db):
            rooms = crud.get_employee_rooms(db, emp.id)
            if rooms:
                room_to_remove = rooms[-1]
                print(f"  Снимаем с {emp.full_name} "
                      f"номер {room_to_remove.room_number}")
                crud.unassign_room_from_employee(db, emp.id, room_to_remove.id)
                remaining = crud.get_employee_rooms(db, emp.id)
                print(f"  Осталось номеров у {emp.full_name}: {len(remaining)}")
                break



        '''
        guests = crud.get_all_guests(db)
        for g in guests:
            print(f"Гость: {g.full_name}")

            employees = crud.get_employees_for_guestORM(db, g.id)

            if not employees:
                print("  Нет данных: у гостя нет броней или к номерам не привязан персонал.")
            else:
                for emp in employees:
                    print(f"  • {emp.full_name} ({emp.position})")
                    
        '''
    finally:
        db.close()


if __name__ == "__main__":
    main()