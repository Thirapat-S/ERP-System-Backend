# quick_bench.py
import os
os.environ["TESTING"] = "1"

import time
from app.utils.security import Security

s = Security()
start = time.perf_counter()
h = s.hash_password("testpassword123")
print(f"hash time: {time.perf_counter() - start:.4f}s")

start = time.perf_counter()
s.verify_password(h, "testpassword123")
print(f"verify time: {time.perf_counter() - start:.4f}s")