
import os
import subprocess
import asyncio
import psutil
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime
from pathlib import Path
from typing import Literal


from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="TachyonPulse API",
    description="Backend API for the TachyonPulse profiler",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent
PYTHON315 = Path(r"C:\Python315\python.exe")
PYTHON315_HOME = Path(
    r"C:\Users\nohit\AppData\Local\Programs\Python\Python315"
)


class ProfileRequest(BaseModel):
    pid: int = Field(gt=0)
    duration: int = Field(default=10, ge=1, le=300)
    flamegraph: bool = True
    output_file: str = "api_profile.html"
    async_aware: bool = False
    async_mode: Literal["running", "all"] = "all"
    native: bool = False


@app.get("/")
def home():
    return {
        "message": "Welcome to TachyonPulse API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "TachyonPulse",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/profile")
def start_profile(request: ProfileRequest):

    if not PYTHON315.is_file():
        raise HTTPException(
            status_code=500,
            detail="Python 3.15 executable not found."
        )

    if request.native and request.async_aware:
        raise HTTPException(
            status_code=400,
            detail="Native and async-aware profiling cannot be combined."
        )

    if not request.flamegraph:
        raise HTTPException(
            status_code=400,
            detail="Flamegraph output is currently required."
        )

    if (
        Path(request.output_file).name != request.output_file
        or not request.output_file.lower().endswith(".html")
    ):
        raise HTTPException(
            status_code=400,
            detail="Use a simple HTML filename without folder paths."
        )

    command = [
        str(PYTHON315),
        str(BASE_DIR / "main.py"),
        "--pid", str(request.pid),
        "--duration", str(request.duration),
        "--flamegraph",
        "--output", request.output_file,
    ]

    if request.async_aware:
        command.extend(["--async-aware", "--async-mode", request.async_mode])

    if request.native:
        command.append("--native")

    environment = os.environ.copy()
    environment["PYTHONHOME"] = str(PYTHON315_HOME)

    try:
        result = subprocess.run(
            command,
            cwd=str(BASE_DIR),
            env=environment,
            capture_output=True,
            text=True,
            timeout=request.duration + 45
        )

        return {
            "success": result.returncode == 0,
            "pid": request.pid,
            "duration": request.duration,
            "return_code": result.returncode,
            "output_file": (
                request.output_file if result.returncode == 0 else None
            ),
            "stdout": result.stdout,
            "stderr": result.stderr
        }

    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail="Profiling session timed out."
        )

    except OSError as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to start profiler: {error}"
        )
@app.websocket("/ws/live")
async def live_updates(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            cpu_usage = psutil.cpu_percent(interval=None)
            memory = psutil.virtual_memory()

            await websocket.send_json({
                "status": "connected",
                "service": "TachyonPulse",
                "message": "Live system monitoring is active",
                "cpu_percent": cpu_usage,
                "memory_percent": memory.percent,
                "memory_mb": round(memory.used / (1024 * 1024), 2),
                "timestamp": datetime.now().isoformat()
            })

            await asyncio.sleep(2)

    except WebSocketDisconnect:
        print("WebSocket client disconnected.")