
"""
TachyonPulse - Async Profiling Test Application
"""

import asyncio
import json
import os


async def json_worker():
    """Simulate JSON processing inside an async coroutine."""

    data = {
        "users": [
            {"id": i, "name": f"user_{i}", "active": True}
            for i in range(5000)
        ]
    }

    payload = json.dumps(data)

    while True:
        await asyncio.sleep(0.1)
        for _ in range(100):
            json.loads(payload)


async def background_worker():
    """Simulate an asynchronous background task."""

    while True:
        await asyncio.sleep(0.5)
        print("Background task running...")


async def main():
    print("TachyonPulse Async Test Application")
    print(f"Process ID: {os.getpid()}")
    print("Application is running. Press Ctrl+C to stop.")

    await asyncio.gather(
        json_worker(),
        background_worker(),
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Async test application stopped.")
