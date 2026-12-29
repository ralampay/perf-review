# Concurrency

Record arrivals, active workers, queue depth and wait, completion latency, rejected work and errors. Sweep concurrency with constant offered load, then vary load with a fixed pool. Look for threads per request, duplicated worker memory, lock convoys, redundant barriers, task churn and CPU oversubscription. Distinguish blocked time from spin.

Try bounded queues and explicit backpressure, smaller lock regions or fewer workers. Verify cancellation, fairness, timeouts, ordering, atomicity and shutdown under saturation. Test slow consumers. A throughput gain from dropped work fails correctness. For open-loop latency, measure from scheduled arrival to completion to include queue delay.
