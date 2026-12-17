from concurrent import futures
import grpc
import time
from sqlalchemy import func
import recommendation_pb2_grpc
import recommendation_pb2

from database import SessionLocal
from models import Booking, Room, BookingService, Service


class RecommendationServicer(recommendation_pb2_grpc.RecommendationServiceServicer):

    def GetRecommendedRooms(self, request, context):
        print(f"\n[gRPC Server] Рекомендация НОМЕРОВ для гостя ID: {request.guest_id}")
        db = SessionLocal()
        try:
            base = db.query(
                Booking.room_id, func.count(Booking.room_id).label('c')
            ).join(Room, Room.id == Booking.room_id) \
                .filter(Room.status == "free") \
                .group_by(Booking.room_id) \
                .order_by(Booking.room_id.asc())

            # история гостя среди свободных
            rows = base.filter(Booking.guest_id == request.guest_id).all()
            single_reason = "Ваш любимый свободный номер (бронирован {n} раз(а))"
            multi_reason = "Один из ваших любимых свободных номеров (бронирован {n} раз(а))"

            # все популярные свободные в отеле
            if not rows:
                rows = base.all()
                single_reason = "Самый популярный свободный номер в отеле (бронирован {n} раз(а))"
                multi_reason = "Один из самых популярных свободных номеров в отеле (бронирован {n} раз(а))"

            # Общая обработка: максимум + все победители (ничья = все)
            top = max(r.c for r in rows)
            winners = [r for r in rows if r.c == top]
            reason = (single_reason if len(winners) == 1 else multi_reason).format(n=top)

            ids = [w.room_id for w in winners]
            rooms = db.query(Room).filter(Room.id.in_(ids)) \
                .order_by(Room.id.asc()).all()

            for r in rooms:
                yield recommendation_pb2.RoomItem(
                    room_id=r.id, room_number=r.room_number,
                    room_type=r.room_type, reason=reason,
                )
        finally:
            db.close()


    def GetRecommendedServices(self, request, context):
        print(f"\n[gRPC Server] Рекомендация УСЛУГ для гостя ID: {request.guest_id}")
        db = SessionLocal()
        try:
            base = db.query(
                Service.id, Service.service_name, Service.service_price,
                func.sum(BookingService.quantity).label('c')
            ).join(BookingService, Service.id == BookingService.service_id) \
             .join(Booking, BookingService.booking_id == Booking.id) \
             .group_by(Service.id, Service.service_name, Service.service_price) \
             .order_by(Service.id.asc())

            # история гостя
            rows = base.filter(Booking.guest_id == request.guest_id).all()
            single_reason = "Ваша любимая услуга (заказана {n} раз(а))"
            multi_reason = "Одна из ваших любимых услуг (заказана {n} раз(а))"

            # глобальный топ
            if not rows:
                rows = base.all()
                single_reason = "Самая популярная услуга у наших гостей (заказана {n} раз(а))"
                multi_reason = "Одна из самых популярных услуг у наших гостей (заказана {n} раз(а))"

            if not rows:
                return recommendation_pb2.ServicesListResponse(services=[])

            top = max(r.c for r in rows)
            winners = [r for r in rows if r.c == top]
            reason = (single_reason if len(winners) == 1 else multi_reason).format(n=top)

            items = [
                recommendation_pb2.ServiceItem(
                    service_id=w.id, service_name=w.service_name,
                    price=float(w.service_price), reason=reason,
                )
                for w in winners
            ]
            return recommendation_pb2.ServicesListResponse(services=items)
        finally:
            db.close()


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    recommendation_pb2_grpc.add_RecommendationServiceServicer_to_server(
        RecommendationServicer(), server
    )
    server.add_insecure_port('[::]:50052')
    server.start()
    print("=== gRPC Сервер Рекомендаций запущен на порту 50052 ===")
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)


if __name__ == '__main__':
    serve()