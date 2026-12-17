import os

import grpc
import recommendation_pb2
import recommendation_pb2_grpc

# Один канал на процесс. Создаётся при импорте, живёт до завершения.
# gRPC-каналы переиспользуют HTTP/2-соединение.
_channel = grpc.insecure_channel(os.getenv("GRPC_TARGET", "localhost:50052"))
_stub = recommendation_pb2_grpc.RecommendationServiceStub(_channel)


def get_room_recommendations(guest_id: int):
    """Список protobuf RoomItem (все победители)."""
    request = recommendation_pb2.RecommendationRequest(guest_id=guest_id)
    response = _stub.GetRecommendedRooms(request, timeout=20)
    return response


def get_service_recommendations(guest_id: int):
    """Список protobuf ServiceItem (все победители)."""
    request = recommendation_pb2.RecommendationRequest(guest_id=guest_id)
    response = _stub.GetRecommendedServices(request, timeout=5)
    return response.services