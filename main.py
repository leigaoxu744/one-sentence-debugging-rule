# Entry sentence: If it only breaks under load, reproduce it with one concurrent request at a time, then add a lock or queue at the exact shared write, not everywhere.
"""One-Sentence Debugging Rule.

"If it only breaks under load, reproduce it with one concurrent request
at a time, then add a lock or queue at the exact shared write, not
everywhere."

Run with: python3 main.py

This demo shows a shared counter that loses updates under load, then
fixes it with a lock only at the exact shared write.

The rule in action:
1. Reproduce with one concurrent request at a time: run the same
   workload with 1, 2, then 10 concurrent workers and watch the
   lost updates appear only as concurrency grows.
2. Fix only the shared write: the lock wraps just the read-modify-write
   of the shared counter, not the whole worker.
"""

import threading
import time

RULE = (
    "If it only breaks under load, reproduce it with one concurrent "
    "request at a time, then add a lock or queue at the exact shared "
    "write, not everywhere."
)

counter = 0
lock = threading.Lock()


def increment_without_lock(n):
    """Increment the shared counter with no synchronisation.

    The tiny sleep between reading and writing the shared counter
    stands in for real work between a read and its write (a network
    call, a serialisation step); it lets another thread slip in and
    overwrite the value, which is exactly how the update gets lost
    under load.
    """
    global counter
    for _ in range(n):
        tmp = counter
        time.sleep(0)  # yield so another thread can read the same value
        tmp += 1
        counter = tmp


def increment_with_lock(n):
    """Increment the shared counter, locking only the shared write."""
    global counter
    for _ in range(n):
        with lock:
            counter += 1


def run(fn, label, threads, per_thread=1000):
    global counter
    counter = 0
    workers = [
        threading.Thread(target=fn, args=(per_thread,)) for _ in range(threads)
    ]
    for t in workers:
        t.start()
    for t in workers:
        t.join()
    expected = threads * per_thread
    lost = expected - counter
    print(f"{label}: counter={counter} (expected {expected}, lost {lost})")
    return counter


def main():
    print(RULE)
    print("Reproducing with one concurrent request at a time:")
    for threads in (1, 2, 10):
        run(increment_without_lock, f"  {threads} worker(s), no lock", threads)
    print("Fixing it with a lock only at the exact shared write:")
    locked = run(
        increment_with_lock, "  10 workers, locked", 10
    )
    assert locked == 10000, "locked counter should never lose an update"
    print("Locked run is exact: no updates lost.")


if __name__ == "__main__":
    main()
