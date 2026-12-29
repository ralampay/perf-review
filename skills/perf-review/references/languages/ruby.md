# Ruby

Inspect Gemfile.lock, Ruby version, YJIT configuration and RSpec or Minitest tasks. Run with the project's Bundler environment. In a driver record GC.stat before and after each fixed batch. Compare total_allocated_objects and collection count deltas with heap_live_slots after drain. Require objspace and use ObjectSpace.memsize_of_all for approximate Ruby object bytes. Native buffers can be missed.

If installed, use MemoryProfiler.report around the path via memory_profiler and compare allocated versus retained objects. Use StackProf.run with mode :cpu or :wall separately for hot frames and waits. Use benchmark-ips for warmed throughput with identical inputs. Otherwise use Benchmark.realtime plus GC.stat. Check per-item hashes, string interpolation, service object setup and retained job payloads. Preserve encoding, mutability and exception behavior.
