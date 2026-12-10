
"""
TachyonPulse - Command Line Interface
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
        "--duration",
        type=int,
        default=10,
        help="Profiling duration in seconds (default: 10)"
    )

    args = parser.parse_args()

    print("=" * 45)
    print("       Welcome to TachyonPulse")
    print("=" * 45)

    attach_to_process(args.pid, args.duration)


if __name__ == "__main__":
    main()

