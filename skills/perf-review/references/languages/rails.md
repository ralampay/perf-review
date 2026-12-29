# Rails

Read Ruby notes and database.md. Verify RAILS_ENV=test and all resolved database, cache, mail and job destinations before boot. Use synthetic fixtures and isolated workers. Measure requests after boot separately from initialization. Run the existing request spec and service or job test under the same adapter and transaction policy.

Use ActiveSupport::Notifications.subscribed around the service call for sql.active_record. Count uncached application statements separately from cached, schema and transaction events. Count rows with instantiation.active_record payload record_count. Never retain SQL or bindings. Measure GC.stat deltas per request in a single-worker process, then repeat under realistic concurrency.

Check eager associations, redundant hydration, pluck projections, find_each ordering and batch boundaries. Verify callbacks, authorization scopes, nulls and output order. Include job retries and serialization. Without instrumentation compare sanitized query counts from test logs or report a hypothesis.
