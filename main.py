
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

    parser.add_argument(
        "--flamegraph",
        action="store_true",
        help="Generate an HTML flamegraph"
    )

    parser.add_argument(
        "--output",
        default="first_profile.html",
        help="Output HTML filename (default: first_profile.html)"
    )

    args = parser.parse_args()

    print("=" * 45)
    print("       Welcome to TachyonPulse")
    print("=" * 45)

    try:
        return_code = attach_to_process(
            pid=args.pid,
            duration=args.duration,
            flamegraph=args.flamegraph,
            output_file=args.output,
        )
        return return_code

    except ValueError as error:
        parser.error(str(error))

if __name__ == "__main__":
    main()
