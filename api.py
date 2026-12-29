
import os
import subprocess
import asyncio
import psutil
import re

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from datetime import datetime
from pathlib import Path
from typing import Literal


app = FastAPI(
    title="TachyonPulse API",
    description="Backend API for the TachyonPulse profiler",
    version="1.0.0"
)

# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

BASE_DIR = Path(__file__).resolve().parent

PYTHON315 = Path(r"C:\Python315\python.exe")

PYTHON315_HOME = Path(
    r"C:\Users\nohit\AppData\Local\Programs\Python\Python315"
)
def extract_profile_stats(stdout: str):
    stats = {
        "samples_collected": None,
        "sample_rate": None,
        "error_rate": None,
        "root_functions": None,
        "unique_strings": None,
    }

    patterns = {
        "samples_collected": r"Captured ([\d,]+) samples",
        "sample_rate": r"Sample rate: ([\d,.]+) samples/sec",
        "error_rate": r"Error rate: ([\d.]+)",
        "root_functions": r"Flamegraph data: (\d+) root functions",
        "unique_strings": r"(\d+) unique strings",
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, stdout)

        if match:
            value = match.group(1).replace(",", "")

            if key in ("sample_rate", "error_rate"):
                stats[key] = float(value)
            else:
                stats[key] = int(value)

    return stats


# Profiling request model
class ProfileRequest(BaseModel):
    pid: int = Field(gt=0)
    duration: int = Field(default=10, ge=1, le=300)
    flamegraph: bool = True
    output_file: str = "api_profile.html"
    async_aware: bool = False
    async_mode: Literal["running", "all"] = "all"
    native: bool = False


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to TachyonPulse API",
        "status": "running"
    }


# Health endpoint
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "TachyonPulse",
        "timestamp": datetime.now().isoformat()
    }


# Start profiling endpoint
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
        command.extend([
            "--async-aware",
            "--async-mode",
            request.async_mode
        ])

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

        report_path = BASE_DIR / request.output_file
        profile_stats = extract_profile_stats(result.stdout)

        return {
            "success": (
                result.returncode == 0
                and report_path.is_file()
            ),

            "pid": request.pid,
            "duration": request.duration,
            "statistics": profile_stats,
            "return_code": result.returncode,
            "output_file": (
                request.output_file
                if result.returncode == 0
                and report_path.is_file()
                else None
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


# View generated profiling reports
@app.get("/reports/{filename}")
def get_report(filename: str):

    if (
        Path(filename).name != filename
        or not filename.lower().endswith(".html")
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid report filename."
        )

    report_path = BASE_DIR / filename

    if not report_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Profiling report not found."
        )

    return FileResponse(
        path=report_path,
        media_type="text/html",
        filename=filename,
        content_disposition_type="inline"
    )


# Real-time system and process monitoring
@app.websocket("/ws/live")
async def live_updates(
    websocket: WebSocket,
    pid: int | None = None
):
    await websocket.accept()

    process = None

    try:
        if pid is not None:
            process = psutil.Process(pid)
            process.cpu_percent(interval=None)

        while True:

            if process is not None:

                cpu_percent = process.cpu_percent(interval=None)

                memory = process.memory_info()

                memory_mb = round(
                    memory.rss / (1024 * 1024), 2
                )

                message = "Live process monitoring is active"

            else:

                cpu_percent = psutil.cpu_percent(interval=None)

                memory = psutil.virtual_memory()

                memory_mb = round(
                    memory.used / (1024 * 1024), 2
                )

                message = "Live system monitoring is active"

            await websocket.send_json({
                "status": "connected",
                "service": "TachyonPulse",
                "message": message,
                "pid": pid,
                "cpu_percent": cpu_percent,
                "memory_mb": memory_mb,
                "timestamp": datetime.now().isoformat()
            })

            await asyncio.sleep(2)

    except (psutil.NoSuchProcess, psutil.AccessDenied):
        try:
            await websocket.send_json({
                "status": "error",
                "message": f"Cannot monitor process with PID {pid}"
            })
        except WebSocketDisconnect:
            pass

    except WebSocketDisconnect:
        print("WebSocket client disconnected.")
