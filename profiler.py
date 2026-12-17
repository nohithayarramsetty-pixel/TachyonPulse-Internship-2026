
"""
TachyonPulse - Profiler Engine
Supports standard, async-aware, native, and differential profiling.
Includes input validation and error handling.
"""

import os
import subprocess
import sys


def attach_to_process(
    pid: int,
    duration: int = 10,
    flamegraph: bool = False,
    output_file: str = "first_profile.html",
    async_aware: bool = False,
    async_mode: str = "all",
    native: bool = False,
    binary_output_file: str | None = None,
    diff_baseline: str | None = None,
):
    """Attach the profiler to a running Python process."""

    if pid <= 0:
        raise ValueError("PID must be a positive integer.")

    if duration <= 0:
        raise ValueError("Duration must be greater than zero.")

    if async_mode not in ("running", "all"):
        raise ValueError("Async mode must be 'running' or 'all'.")

    if native and async_aware:
        raise ValueError(
            "Native-code profiling is not supported with async-aware profiling."
        )

    selected_outputs = sum(
        [flamegraph, binary_output_file is not None, diff_baseline is not None]
    )

    if selected_outputs > 1:
        raise ValueError(
            "Choose only one output mode: flamegraph, binary baseline, "
            "or differential flamegraph."
        )

    if flamegraph or diff_baseline is not None:
        if not output_file or not output_file.strip():
            raise ValueError("Output filename cannot be empty.")

    if binary_output_file is not None:
        if not binary_output_file.strip():
            raise ValueError("Binary output filename cannot be empty.")

    if diff_baseline is not None:
        if not os.path.isfile(diff_baseline):
            raise ValueError(
                f"Baseline file does not exist: {diff_baseline}"
            )

    if native:
        print("Native-code profiling enabled.")

    command = [
        sys.executable,
        "-m",
        "profiling.sampling",
        "attach",
        "-d",
        str(duration),
        "--realtime-stats",
    ]

    if async_aware:
        command.extend([
            "--async-aware",
            "--async-mode",
            async_mode,
        ])
    else:
        command.append("--all-threads")

        if native:
            command.append("--native")

    if binary_output_file is not None:
        command.extend([
            "--binary",
            "-o",
            binary_output_file,
        ])

    elif diff_baseline is not None:
        command.extend([
            "--diff-flamegraph",
            diff_baseline,
            "-o",
            output_file,
        ])

    elif flamegraph:
        command.extend([
            "--flamegraph",
            "-o",
            output_file,
        ])

    command.append(str(pid))

    print(f"Starting profiler for PID {pid}...")

    if async_aware:
        print(f"Async-aware profiling enabled: {async_mode}")

    if binary_output_file is not None:
        print(f"Saving baseline profile to: {binary_output_file}")

    if diff_baseline is not None:
        print(f"Comparing against baseline: {diff_baseline}")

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
