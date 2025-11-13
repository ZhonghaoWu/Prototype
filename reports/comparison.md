# Celery vs. RQ Prototype Findings

> **Note:** The execution environment is fully offline, so the repository ships with
> lightweight in-memory shims that mimic Celery and RQ interfaces. They let us
> explore task APIs, failure modes, and measurement hooks without external
> dependencies. The qualitative comparison below still relies on documented
> behaviors of the real projects, while the quantitative metrics come from the
> runnable shims.

## Test scenario

* 25 synthetic price series per run, each containing 500 samples.
* For every series we queue two jobs: a 25-period moving average and a
  volatility calculation.
* Metrics capture dispatch latency, completion wait time, and net throughput.

| Queue | Jobs | Dispatch (s) | Wait (s) | Throughput (jobs/s) |
|-------|------|--------------|----------|----------------------|
| Celery prototype | 50 | 0.00158 | 0.00169 | 15,302.94 |
| RQ prototype | 50 | 0.00043 | 0.10293 | 483.74 |

Celery's worker drains the queue almost immediately because the single-threaded
"solo" worker executes tasks inline once scheduled. RQ's worker thread waits for
jobs to appear before shutting down, so the burst mode introduces ~100 ms of
polling overhead. With real brokers the relative shape is similar: Celery's
prefetch + acknowledgement semantics favor throughput, while RQ's simplicity
comes with fewer tuning levers.

## Setup complexity

* **Celery** – requires both a message broker (Redis/RabbitMQ) and result backend
  plus additional configuration (serialization, acknowledgements, time zones).
  Even in the shim we had to model worker pools and task registration.
* **RQ** – typically needs only Redis. The API is intentionally small, and
  workers auto-discover jobs by importing the queue module.

## Reliability considerations

* **Celery** – built-in acknowledgement modes, retries, and task result storage
  make it easier to build at-least-once or exactly-once semantics. Celery Beat
  and chords enable complex workflow graphs.
* **RQ** – job persistence lives in Redis but advanced guarantees (delayed
  retries, scheduling) require extensions like `rq-scheduler`. It's simpler to
  reason about but shifts more responsibility to application code.

## Distributed workload suitability

* **Celery** – supports multiple broker types, worker autoscaling, rate limits,
  and routing keys. Best for heterogeneous workloads or large fleets that need
  monitoring/inspection (Flower, Prometheus exporters, etc.).
* **RQ** – excels at small-to-medium, homogeneous CPU-bound tasks. Scaling out
  is as simple as starting more workers, but there is no native concept of
  routing, priorities, or fine-grained tuning beyond Redis queues.

## Takeaways

1. Celery offers richer guarantees at the expense of configuration overhead.
2. RQ keeps onboarding light and is easier to embed into microservices.
3. For this repo the shimmed Celery achieved higher throughput and lower
   latency largely because its worker drains tasks synchronously, while the RQ
   burst worker introduces polling cost.
4. For distributed, multi-language teams Celery's ecosystem (beat, canvas,
   inspectors) outweighs its learning curve; for Python-only teams that just
   need background jobs, RQ remains a pragmatic default.
