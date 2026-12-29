# JavaScript and TypeScript

Resolve package lock, Node version, transpiler, source maps and test commands. Compare identical production bundles. Use `node --cpu-prof dist/app.js` in private scratch space, map hot frames to sources and separate JIT warmup. For timing use performance.now and marks from node:perf_hooks. Check event-loop delay alongside throughput.

Sample process.memoryUsage() across repeated batches. Distinguish rss, heapUsed, external and arrayBuffers (which can overlap). If necessary use node:v8 writeHeapSnapshot only in an isolated synthetic process with ample memory. Snapshots block execution, can exhaust memory and contain secrets. Inspect retainers privately and export only sanitized summaries. Otherwise use counters. Check listeners, unresolved promises, repeated JSON conversions, buffer slices and unbounded Promise.all fan-out.
