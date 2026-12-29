# Go

Read go.mod, go.sum, build tags and GOMAXPROCS. Run `go test ./...` where safe. For a single package run `go test -run '^$' -bench . -benchmem -count 10 .`. Compare ns/op, B/op and allocs/op independently. Consume outputs and isolate setup.

In a separate run add `-cpuprofile cpu.out -memprofile mem.out` and use `go tool pprof -top cpu.out`. Compare alloc_space and inuse_space views of mem.out. Inspect escaping buffers, slice backing arrays, goroutine leaks and blocked channels. Without profiles use benchmark counters or runtime.ReadMemStats deltas with background activity controlled.
