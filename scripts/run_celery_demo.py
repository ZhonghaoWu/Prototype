"""Schedule sample jobs against the Celery worker and capture metrics."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from celery.contrib.testing.worker import start_worker

from celery_app import app
from celery_app.tasks import moving_average_task, volatility_task
from scripts.financial_data import generate_price_series


RESULTS_PATH = Path("reports/celery_results.json")


def run_demo(job_count: int = 25, series_length: int = 500) -> dict:
    price_series = [generate_price_series(series_length) for _ in range(job_count)]

    with start_worker(app, pool="solo", loglevel="WARNING"):
        dispatch_start = time.perf_counter()
        async_results = []
        for series in price_series:
            async_results.append(moving_average_task.delay(series, 25))
            async_results.append(volatility_task.delay(series))
        dispatch_elapsed = time.perf_counter() - dispatch_start

        completion_start = time.perf_counter()
        outputs = [result.get(timeout=30) for result in async_results]
        completion_elapsed = time.perf_counter() - completion_start

    metrics = {
        "jobs": len(async_results),
        "series_length": series_length,
        "dispatch_seconds": dispatch_elapsed,
        "completion_wait_seconds": completion_elapsed,
        "throughput_jobs_per_second": len(async_results) / (dispatch_elapsed + completion_elapsed),
        "moving_average_sample": outputs[0],
    }
    return metrics


def main() -> None:
    metrics = run_demo()
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
