# one-sentence-debugging-rule
One-Sentence Debugging Rule: If it only breaks under load, reproduce it with one concurrent request at a time, then add a lock or queue at the exact shared write, not everywhere.
