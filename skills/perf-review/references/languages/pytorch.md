# PyTorch

Record torch and accelerator runtime versions, device, dtype, shape distribution, batch size, thread counts, seed, compilation and autocast policy. Warm compilation and kernels first. Compare the same train or eval mode. For inference test model.eval() and torch.inference_mode() only if gradients and later autograd use are unnecessary. Check numerical tolerance and model quality for precision changes.

Use torch.utils.benchmark.Timer.blocked_autorange for isolated operations. For manual CUDA timing call torch.cuda.synchronize(device) immediately before starting and after the final operation. Include transfers only in a labeled end-to-end run. Profile representative steps separately with torch.profiler.profile using CPU and available CUDA activities, profile_memory and optional shape recording. Shape recording can extend lifetimes.

After warmup reset_peak_memory_stats for the selected CUDA device. Compare max_memory_allocated (live tensor storage peak) and max_memory_reserved (allocator pool peak) separately. Record current allocated and reserved after draining. Check retained losses, graphs, unnecessary clones, materialized broadcasts, contiguous copies, intermediate tensors and repeated host transfers. Fall back to synchronized timing and device counters. Label CPU-only findings separately.
