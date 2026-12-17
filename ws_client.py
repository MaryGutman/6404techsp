import asyncio
import websockets
import json
import sys
import pickle
# Получаем ID сотрудника из аргументов командной строки
if len(sys.argv) > 1:
    MY_EMPLOYEE_ID = int(sys.argv[1])
else:
    print("Укажите ваш employee_id: python ws_client.py <id>")
    sys.exit(1)

async def listen_notifications():
    uri = "ws://localhost:8001"
    async with websockets.connect(uri) as websocket:
        await websocket.send(pickle.dumps({
            "type": "identify",
            "employee_id": MY_EMPLOYEE_ID,
        }))
        print(f"=== Клиент (сотрудник ID={MY_EMPLOYEE_ID}) подключен к WebSocket ===")
        print("Ожидание уведомлений...")

        while True:
            try:
                message = await websocket.recv()
                data = pickle.loads(message)

                event = data.get("event")
                payload = data.get("data", {})

                if event == "room_assigned":
                    target_id = payload.get("employee_id")
                    if target_id == MY_EMPLOYEE_ID:
                        print("НОВОЕ ЗАДАНИЕ!")
                        print(f"Сообщение: {payload.get('message')}")
                        print(f"Номер: {payload.get('room_id')}")
                    else:
                        print(f"[пропущено сообщение для сотрудника {target_id}]")
                else:
                    print(f"\nСобытие: {event}, данные: {payload}\n")

            except websockets.exceptions.ConnectionClosed:
                print("Соединение закрыто.")
                break

if __name__ == "__main__":
    asyncio.run(listen_notifications())