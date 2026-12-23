import asyncio
import websockets


async def test():
    async with websockets.connect(
        "ws://127.0.0.1:8000/ws/live"
    ) as websocket:

        for _ in range(3):
            message = await websocket.recv()
            print(message)


asyncio.run(test())