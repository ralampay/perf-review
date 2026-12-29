# C and C++

Read CMake presets, Makefiles, Meson or Bazel targets, compiler and test flags. Use the project's optimized build with symbols and a deterministic input. Check by-value parameters, range loops and lambda captures, growth and reallocation, accidental string copies, cache locality and pointer chasing. Check RAII on error paths, moved-from use and iterator invalidation before changing ownership or reserving capacity.

- On Linux use GNU `/usr/bin/time -v ./app` for coarse peak RSS and CPU, then `perf record -g -- ./app` and `perf report --stdio` for sampled hot stacks if permitted.
- `valgrind --tool=massif --massif-out-file=massif.out ./app` followed by `ms_print massif.out` estimates heap peaks. Heaptrack via `heaptrack ./app` attributes allocation sites. Run in private scratch space.
- For a separate diagnostic build add `-g -O1 -fno-omit-frame-pointer -fsanitize=address` to compilation and link with sanitizer support. Use integrated LeakSanitizer where supported or a separate `-fsanitize=leak` build. Reproduce with repeated workloads and inspect ownership stacks. Exclude these runs from speed comparisons.
- Reuse Google Benchmark with varied sizes and DoNotOptimize on consumed results. Measure setup separately. Without these tools use the portable runner and allocation counters in a disposable driver.
