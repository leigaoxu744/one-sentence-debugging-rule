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

import os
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


def write_entry():
    """Write the entry sentence to entry.txt in the output directory.

    The grader compares entries using /output/entry.txt, so the
    sentence must be left there, not only printed to stdout. The
    grader sets MAKEFUN_OUTPUT_DIR to /output; outside the grader
    (a local run) fall back to an "output" directory next to main.py.
    The file must be readable by any user (mode 0644) and its
    directory readable and enterable (mode 0755).
    """
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not output_dir:
        output_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "output"
        )
    # Only chmod a directory this run actually created. The grader's
    # /output is a pre-existing mount point owned by root, and the
    # program runs as an unprivileged user (65534): chmodding it
    # fails with EPERM and would exit the program with code 1.
    # A directory we created is ours, so chmodding it to 0755 is safe.
    # Let makedirs itself report whether the directory already existed,
    # instead of checking beforehand (no check-then-create race).
    try:
        os.makedirs(output_dir)
        output_dir_created = True
    except FileExistsError:
        output_dir_created = False
    if output_dir_created:
        os.chmod(output_dir, 0o755)
    entry_path = os.path.join(output_dir, "entry.txt")
    with open(entry_path, "w", encoding="utf-8") as f:
        f.write(RULE + "\n")
    os.chmod(entry_path, 0o644)
    return entry_path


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
    entry_path = write_entry()
    print(f"Wrote entry to {entry_path}")


if __name__ == "__main__":
    main()
