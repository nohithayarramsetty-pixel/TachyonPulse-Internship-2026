import asyncio
import sys
import websockets


async def test(pid):
    uri = f"ws://127.0.0.1:8000/ws/live?pid={pid}"

    try:
        async with websockets.connect(uri) as websocket:
            print(f"Connected to live monitoring for PID: {pid}")

            for _ in range(3):
                message = await websocket.recv()
                print(message)

    except Exception as error:
        print(f"WebSocket test failed: {error}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python test_pid.py <PID>")
        sys.exit(1)

    asyncio.run(test(int(sys.argv[1])))