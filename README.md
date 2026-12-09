# one-sentence-debugging-rule

If it only breaks under load, reproduce it with one concurrent request at a time, then add a lock or queue at the exact shared write, not everywhere.

Run the demo with `python main.py`. It shows a shared counter that loses updates under load, then fixes it with a lock only at the exact shared write.
