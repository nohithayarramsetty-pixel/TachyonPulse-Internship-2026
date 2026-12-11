

"""
TachyonPulse - Profiler Engine

Provides a Python interface to the built-in
Python 3.15 sampling profiler.
"""

import subprocess
import sys

def attach_to_process(
    pid: int,
    duration: int = 10,
    flamegraph: bool = False,
    output_file: str = "first_profile.html",
):
    """Attach Tachyon to a running Python process."""

    if pid <= 0:
        raise ValueError("PID must be a positive integer.")

    if duration <= 0:
        raise ValueError("Duration must be greater than zero.")

    command = [
        sys.executable,
        "-m",
        "profiling.sampling",
        "attach",
        "-d",
        str(duration),
        "--all-threads",
        "--realtime-stats",
    ]

    if flamegraph:
        command.extend([
            "--flamegraph",
            "-o",
            output_file,
        ])

    command.append(str(pid))

    print(f"Starting profiler for PID {pid}...")

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=duration + 30,
        )

        print(result.stdout)

        if result.returncode != 0:
            print("Profiler error:")
            print(result.stderr)

        return result.returncode

    except subprocess.TimeoutExpired:
        print("Profiling session timed out.")
        return 1

    except OSError as error:
        print(f"Unable to start profiler: {error}")
        return 1