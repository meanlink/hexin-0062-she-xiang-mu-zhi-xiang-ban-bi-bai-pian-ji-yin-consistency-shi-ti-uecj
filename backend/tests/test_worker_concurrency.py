import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event, Lock

# Make `import core` / `import domain` work without installing the package.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class FakeQueue:
    """In-memory stand-in for the jobs table with FOR UPDATE SKIP LOCKED."""

    def __init__(self, size, job_latency):
        self._lock = Lock()
        self._next_id = 0
        self.size = size
        self.job_latency = job_latency
        self.processed = []

    def perform_one(self):
        with self._lock:
            if self._next_id >= self.size:
                return False
            job_id = self._next_id
            self._next_id += 1
        time.sleep(self.job_latency)  # stand-in for feature extraction + SVM fit
        self.processed.append(job_id)
        return True


def drain(queue, concurrency, poll):
    stop = Event()

    def loop():
        while not stop.is_set():
            if not queue.perform_one():
                stop.wait(poll)

    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [pool.submit(loop) for _ in range(concurrency)]
        while len(queue.processed) < queue.size:
            time.sleep(0.002)
        stop.set()
        for future in futures:
            future.result()


def test_twelve_concurrent_jobs_finish_well_under_600ms():
    queue = FakeQueue(size=12, job_latency=0.05)
    start = time.perf_counter()
    drain(queue, concurrency=12, poll=0.005)
    elapsed_ms = (time.perf_counter() - start) * 1000

    assert len(queue.processed) == 12
    # Serial work alone is ~600ms; 12-way parallel processing plus the 5ms
    # poll must stay inside the read-back budget of p95 <= 600ms.
    assert elapsed_ms < 600


def test_single_worker_cannot_meet_the_budget():
    # Documents why the previous single-threaded worker failed the 12-way SLA.
    queue = FakeQueue(size=12, job_latency=0.05)
    start = time.perf_counter()
    while queue.perform_one():
        pass
    elapsed_ms = (time.perf_counter() - start) * 1000
    assert len(queue.processed) == 12
    assert elapsed_ms >= 550
