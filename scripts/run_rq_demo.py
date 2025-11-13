"""Schedule sample jobs against an RQ worker and capture metrics."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from redis import Redis
from rq import Queue, SimpleWorker

from rq_app.jobs import moving_average_job, volatility_job
from scripts.financial_data import generate_price_series


RESULTS_PATH = Path("reports/rq_results.json")


def run_demo(job_count: int = 25, series_length: int = 500) -> dict:
    redis_conn = Redis()
    queue = Queue("financial", connection=redis_conn)

    price_series = [generate_price_series(series_length) for _ in range(job_count)]

    dispatch_start = time.perf_counter()
    jobs = []
    for series in price_series:
        jobs.append(queue.enqueue(moving_average_job, series, 25))
        jobs.append(queue.enqueue(volatility_job, series))
    dispatch_elapsed = time.perf_counter() - dispatch_start

    completion_start = time.perf_counter()
    worker = SimpleWorker([queue])
    worker.work(burst=True, logging_level="WARNING")
    for job in jobs:
        job.refresh()
    completion_elapsed = time.perf_counter() - completion_start

    metrics = {
        "jobs": len(jobs),
        "series_length": series_length,
        "dispatch_seconds": dispatch_elapsed,
        "completion_wait_seconds": completion_elapsed,
        "throughput_jobs_per_second": len(jobs) / (dispatch_elapsed + completion_elapsed),
        "moving_average_sample": jobs[0].result,
    }
    return metrics


def main() -> None:
    metrics = run_demo()
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
