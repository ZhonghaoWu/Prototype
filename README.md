# Prototype

Research and prototype job queuing with Celery and RQ.

## Overview

The repository includes runnable demos that enqueue dummy financial-analysis
workloads (moving averages and volatility) into Celery- and RQ-like workers. The
execution environment is offline, so the repo bundles lightweight shims that
imitate the real libraries' APIs closely enough to explore their ergonomics and
measurements. The qualitative findings in `reports/comparison.md` rely on the
actual Celery/RQ documentation, while the numbers come from the shims.

## Project layout

```
celery/              # Minimal Celery-compatible shim (worker + task registry)
celery_app/          # Celery configuration + analytics tasks
rq/                  # Minimal RQ-compatible shim (queue, worker, job model)
rq_app/              # RQ job implementations mirroring the Celery tasks
scripts/             # Data generation + runnable demos for each queue
reports/             # JSON metrics and the Celery vs. RQ write-up
```

## Running the demos

```bash
python scripts/run_celery_demo.py
python scripts/run_rq_demo.py
```

Each script saves metrics in `reports/*_results.json` and prints them to stdout.
Refer to `reports/comparison.md` for the head-to-head write-up.
