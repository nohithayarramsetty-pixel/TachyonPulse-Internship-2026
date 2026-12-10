
import time
import os

def simulate_work():
    print(f"Test application running. PID: {os.getpid()}")

    while True:
        total = sum(range(100_000))
        time.sleep(0.2)


if __name__ == "__main__":
    simulate_work()
