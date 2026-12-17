import os

import pika
import json
import pickle


def rabbitmq_parameters():
    return pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "localhost"),
        credentials=pika.PlainCredentials(
            os.getenv("RABBITMQ_DEFAULT_USER", "guest"),
            os.getenv("RABBITMQ_DEFAULT_PASS", "guest"),
        ),
    )


def send_notification(event_type: str, message_data: dict):
    try:
        # API подключается  к локальному RabbitMQ (устанавливаем тсп соединение)
        connection = pika.BlockingConnection(rabbitmq_parameters())
        channel = connection.channel() #виртуальное соединение
        # Создаем очередь (если её еще нет)
        channel.queue_declare(queue='hotel_notifications', durable=True) #делаем ее надежной чтобы не пропала при перезапуске ,если очередь есть ребит просто подтвердит

        channel.confirm_delivery()


        # Формируем сообщение
        payload = {
            "event": event_type,# это строка "room_assigned"
            "data": message_data #словарь который передали из апи
        }
        # Отправляем в очередь
        channel.basic_publish( #отправляем данные брокеру
            exchange='',#используем прямой обмен
            routing_key='hotel_notifications',#сообщение попадает в очередь с таким именем
            body=pickle.dumps(payload), #превращает питон словарь в строчку жсон(внутри пика кодируется в байты)
            properties = pika.BasicProperties(delivery_mode=2)
        )
        print(f" [API] Отправлено событие в RabbitMQ: {event_type}")
        connection.close()
    except Exception as e:
        print(f" [API] Ошибка отправки в RabbitMQ: {e}")