
"""
TachyonPulse - Profiler Engine
Includes input validation and error handling.
"""

import subprocess
import sys

def attach_to_process(
    pid: int,
    duration: int = 10,
    flamegraph: bool = False,
    output_file: str = "first_profile.html",
):
    """Attach the profiler to a running Python process."""

    # Validate process ID
    if pid <= 0:
        raise ValueError("PID must be a positive integer.")

    # Validate profiling duration
    if duration <= 0:
        raise ValueError("Duration must be greater than zero.")

    if flamegraph and not output_file.strip():
        raise ValueError("Output filename cannot be empty.")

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

        if result.stdout:
            print(result.stdout)

        if result.returncode != 0:
            print("ERROR: Profiling failed.")

            if result.stderr:
                print(result.stderr)

            return result.returncode

        print("Profiling completed successfully.")
        return 0

    except subprocess.TimeoutExpired:
        print("ERROR: Profiling session timed out.")
        return 1

    except PermissionError:
        print("ERROR: Permission denied while accessing the target process.")
        return 1

    except FileNotFoundError as error:
        print(f"ERROR: Profiler executable or module not found: {error}")
        return 1

    except OSError as error:
        print(f"ERROR: Unable to start profiler: {error}")
        return 1

