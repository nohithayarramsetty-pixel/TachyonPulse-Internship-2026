
"""
TachyonPulse - Command Line Interface
Supports standard and async-aware profiling.
"""

import argparse
from profiler import attach_to_process


def main():
    parser = argparse.ArgumentParser(
        description="TachyonPulse - Python Process Profiler"
    )

    parser.add_argument(
        "--pid",
        type=int,
        required=True,
        help="Process ID to profile"
    )
    parser.add_argument(
       "--native",
        action="store_true",
        help="Include native-code frames in profiling",
    )

    parser.add_argument(
        "--duration",
        type=int,
        default=10,
        help="Profiling duration in seconds (default: 10)"
    )

    parser.add_argument(
        "--flamegraph",
        action="store_true",
        help="Generate an HTML flamegraph"
    )

    parser.add_argument(
        "--output",
        default="first_profile.html",
        help="Output HTML filename"
    )

    parser.add_argument(
        "--binary-output",
        help="Save a binary baseline profile to this file"
    )

    parser.add_argument(
        "--diff-baseline",
        help="Generate a differential flamegraph using an existing baseline file"
    )


    parser.add_argument(
        "--async-aware",
        action="store_true",
        help="Enable async-aware profiling"
    )

    parser.add_argument(
        "--async-mode",
        choices=["running", "all"],
        default="all",
        help="Async task mode: running or all (default: all)"
    )

    args = parser.parse_args()

    print("=" * 45)
    print("       Welcome to TachyonPulse")
    print("=" * 45)

    try:
        return_code = attach_to_process(
            native=args.native,
            pid=args.pid,
            duration=args.duration,
            flamegraph=args.flamegraph,
            output_file=args.output,
            binary_output_file=args.binary_output,
            diff_baseline=args.diff_baseline,
            async_aware=args.async_aware,
            async_mode=args.async_mode,
        )

        return return_code

    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
