"""
One-Sentence Debugging Rule
"If it only breaks under load, reproduce it with one concurrent request at a time, then add a lock or queue at the exact shared write, not everywhere."
Run with: python main.py
This demo shows a shared counter that loses updates under load, then fixes it with a lock only at the exact shared write.
"""
import threading

counter = 0
lock = threading.Lock()

def increment_without_lock(n):
    global counter
    for _ in range(n):
        tmp = counter
        tmp += 1
        counter = tmp

def increment_with_lock(n):
    global counter
    for _ in range(n):
        with lock:
            counter += 1

def run(fn, label):
    global counter
    counter = 0
    threads = [threading.Thread(target=fn, args=(1000,)) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"{label}: counter={counter} (expected 10000)")

if __name__ == "__main__":
    print("If it only breaks under load, reproduce it with one concurrent request at a time, then add a lock or queue at the exact shared write, not everywhere.")
    run(increment_without_lock, "without lock")
    run(increment_with_lock, "with lock at the exact shared write")
