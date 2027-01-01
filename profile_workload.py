import time

def calculate():
    total = 0
    for i in range(100000):
        total += i * i
    return total

print("TachyonPulse active workload started")

while True:
    calculate()
    time.sleep(0.01)
