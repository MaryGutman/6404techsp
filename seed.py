from datetime import date
from database import SessionLocal, Base, engine
import crud
import security


def seed():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # ============ РОЛИ ============
        admin_role = crud.create_role(db, "admin", "Администратор — полный доступ")
        reception_role = crud.create_role(db, "reception", "Сотрудник ресепшн — работа с гостями и бронями")
        service_role = crud.create_role(db, "service", "Обслуживающий персонал")

        # ============ СОТРУДНИКИ ============
        admin = crud.create_employee(db, "admin1", "Смирнов Пётр Петрович", "Администратор", admin_role.id,
                                     security.get_password_hash("12345"))
        receptionist = crud.create_employee(db, "reception1", "Кузнецова Ольга Ивановна", "Сотрудник ресепшн",
                                            reception_role.id, security.get_password_hash("12345"))

        # Три горничные
        maid1 = crud.create_employee(db, "maid1", "Сидорова Мария Алексеевна", "Горничная", service_role.id,
                                     security.get_password_hash("12345"))
        maid2 = crud.create_employee(db, "maid2", "Иванова Светлана Игоревна", "Горничная", service_role.id,
                                     security.get_password_hash("12345"))
        maid3 = crud.create_employee(db, "maid3", "Петрова Ольга Дмитриевна", "Горничная", service_role.id,
                                     security.get_password_hash("12345"))

        tech = crud.create_employee(db, "tech1", "Козлов Дмитрий Сергеевич", "Водитель", service_role.id,
                                    security.get_password_hash("12345"))
        waiter = crud.create_employee(db, "waiter1", "Морозова Екатерина Павловна", "Официант", service_role.id,
                                      security.get_password_hash("12345"))

        # ============ ГОСТИ И ПАСПОРТА ============
        # Гость 1: Постоянный клиент (любит 101 и Завтраки)
        g1 = crud.create_guest(db, "Иванов Иван Иванович", "ivanov@mail.ru", "+79123456789")
        crud.create_passport(db, g1.id, "1234", "567890", "ОВД г. Самара", date(2015, 5, 20))

        # Гость 2: Любит 102 и SPA
        g2 = crud.create_guest(db, "Петрова Анна Сергеевна", "petrova@mail.ru", "+79876543210")
        crud.create_passport(db, g2.id, "4321", "098765", "ОВД г. Москва", date(2018, 3, 15))

        # Гость 3: НОВЫЙ ГОСТЬ (без истории броней — для проверки холодного старта)
        g3 = crud.create_guest(db, "Сидоров Никита Владимирович", "sidorov@mail.ru", "+79990001122")
        crud.create_passport(db, g3.id, "1111", "222333", "ОВД г. Казань", date(2020, 1, 10))

        # ============ НОМЕРА ============
        room101 = crud.create_room(db, "101", "Стандарт", 3500.0, 2)
        room102 = crud.create_room(db, "102", "Люкс", 8000.0, 3)
        room103 = crud.create_room(db, "103", "Стандарт", 3500.0, 2)

        # ============ УСЛУГИ ============
        breakfast = crud.create_service(db, "Завтрак", 500.0, "Завтрак в номер")
        transfer = crud.create_service(db, "Трансфер", 1500.0, "Трансфер из аэропорта")
        spa = crud.create_service(db, "SPA", 3000.0, "SPA-процедуры")

        # ============ БРОНИРОВАНИЯ (Для рекомендаций) ============
        # Гость 1 бронирует 101 дважды и 103 один раз (любимый будет 101)
        b1_g1 = crud.create_booking(db, g1.id, room101.id, receptionist.id, date(2026, 6, 1), date(2026, 6, 5))
        b2_g1 = crud.create_booking(db, g1.id, room101.id, receptionist.id, date(2026, 7, 1), date(2026, 7, 5))
        b3_g1 = crud.create_booking(db, g1.id, room103.id, receptionist.id, date(2026, 8, 1), date(2026, 8, 5))

        # Гость 2 бронирует 102 дважды (любимый будет 102)
        b1_g2 = crud.create_booking(db, g2.id, room102.id, receptionist.id, date(2026, 6, 10), date(2026, 6, 15))
        b2_g2 = crud.create_booking(db, g2.id, room102.id, receptionist.id, date(2026, 7, 10), date(2026, 7, 15))

        # ============ УСЛУГИ В БРОНИРОВАНИЯХ ============
        # Гость 1 заказывает Завтрак 2 раза и еще 3 раза (итого 5) и Трансфер 1 раз (любимая услуга - Завтрак)
        crud.add_service_to_booking(db, b1_g1.id, breakfast.id, quantity=2)
        crud.add_service_to_booking(db, b2_g1.id, breakfast.id, quantity=3)
        crud.add_service_to_booking(db, b3_g1.id, transfer.id, quantity=1)

        # Гость 2 заказывает SPA 2 раза и Завтрак 1 раз (любимая услуга - SPA)
        crud.add_service_to_booking(db, b1_g2.id, spa.id, quantity=2)
        crud.add_service_to_booking(db, b2_g2.id, breakfast.id, quantity=2)

        # ============ НАЗНАЧЕНИЯ ПЕРСОНАЛУ ============
        crud.assign_room_to_employee(db, maid1.id, room101.id)
        crud.assign_room_to_employee(db, maid2.id, room102.id)
        crud.assign_room_to_employee(db, maid3.id, room103.id)
        crud.assign_room_to_employee(db, tech.id, room101.id)
        crud.assign_room_to_employee(db, waiter.id, room101.id)

        print("Тестовые данные успешно добавлены. Пароль для всех сотрудников: 12345")
        print("--- ДАННЫЕ ДЛЯ ПРОВЕРКИ gRPC РЕКОМЕНДАЦИЙ ---")
        print("Гость 1 (ID=1): Любимый номер 101, Любимая услуга 'Завтрак'")
        print("Гость 2 (ID=2): Любимый номер 102, Любимая услуга 'SPA'")
        print("Гость 3 (ID=3): Без броней (проверка холодного старта)")
    finally:
        db.close()


if __name__ == "__main__":
    seed()