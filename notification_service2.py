import asyncio
import pickle
import threading

import pika
import websockets

from message_broker import rabbitmq_parameters

connected_clients = {}   # подключенные
pending_messages = {}    # сообщения, ждущие клиента
pending_lock = threading.Lock()


async def send_to_employee(employee_id: int, message: dict) -> bool:
    ws = connected_clients.get(employee_id)
    if ws is None:
        return False

    await ws.send(pickle.dumps(message))
    return True


async def flush_pending(websocket, employee_id: int):
    with pending_lock:
        messages = pending_messages.pop(employee_id, [])

    for message in messages:
        await websocket.send(pickle.dumps(message))
        print(f" [WS] Отдано отложенное сообщение employee_id={employee_id}")


async def ws_handler(websocket):
    employee_id = None
    try:

        first = pickle.loads(await asyncio.wait_for(websocket.recv(), timeout=10))

        employee_id = int(first["employee_id"])
        connected_clients[employee_id] = websocket
        print(f" [WS] Подключился employee_id={employee_id}")

        # Отдаём всё, что накопилось, пока клиента не было
        await flush_pending(websocket, employee_id)

        async for _ in websocket:
            pass  # клиенты только слушают

    except websockets.exceptions.ConnectionClosed:
        pass
    except Exception as e:
        print(f" [WS] Ошибка: {e}")
    finally:
        if employee_id is not None:
            connected_clients.pop(employee_id, None)
            print(f" [WS] Отключился employee_id={employee_id}")


async def start_websocket_server():
    async with websockets.serve(ws_handler, "0.0.0.0", 8001):
        print("=== WebSocket Сервер запущен на ws://localhost:8001 ===")
        await asyncio.Future()


def rabbitmq_consumer(loop):
    def callback(ch, method, properties, body):
        message = pickle.loads(body)
        employee_id = message.get("data", {}).get("employee_id")

        employee_id = int(employee_id)

        future = asyncio.run_coroutine_threadsafe(
            send_to_employee(employee_id, message), loop
        )
        delivered = future.result(timeout=5.0)

        if not delivered:
            with pending_lock:
                pending_messages.setdefault(employee_id, []).append(message)
                print(f" [Notification] employee_id={employee_id} offline, сохранено в pending")

        # Подтверждаем только теперь — сообщение либо доставлено, либо сохранено
        ch.basic_ack(delivery_tag=method.delivery_tag)

    connection = pika.BlockingConnection(rabbitmq_parameters())
    channel = connection.channel()
    channel.queue_declare(queue="hotel_notifications", durable=True)
    channel.basic_qos(prefetch_count=1)

    channel.basic_consume(
        queue="hotel_notifications",
        on_message_callback=callback,
        auto_ack=False,
    )
    print(" [Notification] Ожидание сообщений из RabbitMQ...")
    channel.start_consuming()


if __name__ == "__main__":
    main_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(main_loop)

    threading.Thread(
        target=rabbitmq_consumer, args=(main_loop,), daemon=True
    ).start()

    main_loop.run_until_complete(start_websocket_server())