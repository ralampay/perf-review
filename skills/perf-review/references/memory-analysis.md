# Memory

Sketch a lifetime diagram covering initialization, peak overlap, release and idle. Count temporary copies per record, repeated construction, boxing, oversized representations and capacity left after growth. Inspect resource ownership on exceptions and early exits. Check for retained closures, reference cycles, unbounded caches, logs, buffers and abandoned iterators.

Repeat the same request after warmup and compare live heap snapshots at equivalent quiescent points. Track allocation count and cumulative bytes separately from retained bytes and peak resident pages. A growing RSS can reflect fragmentation, shared pages, pools or delayed collection. Confirm a leak with growth and an ownership path after expected release. Compare forced GC only in a labeled diagnostic run.

Prefer dropping an intermediate, bounded batches or lazy consumption where the consumer really streams. Confirm downstream buffering, ordering, backpressure and when errors surface. Use in-place mutation only after excluding aliases, shared readers and rollback needs. Check memory under concurrency and peak overlap during resizing.
