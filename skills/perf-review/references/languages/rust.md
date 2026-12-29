# Rust

Inspect Cargo.lock, features, target and profile. Compare `cargo test` and existing `cargo bench` targets with matched feature flags. Use Criterion groups with parameterized input and black_box, separating allocation setup from measured work. Sample a symbolized release binary with `perf record -g -- ./target/release/app` if permitted.

Inspect Clone, collect, string formatting, Vec growth, Arc lifetimes and contention. Use an existing DHAT allocator configuration or Heaptrack on the executable for allocation stacks. Avoid adding a global allocator to production. Fall back to release process measurements. Preserve borrow lifetimes, panic handling and drop timing.
