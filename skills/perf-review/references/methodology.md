# Scope and evidence

Start with a user-visible operation, input distribution, performance budget and correctness oracle. Write down the failure symptom and the observation that would disprove the proposed explanation. Trace entry point → transformation → external boundary → output. Include cold and steady-state paths separately when relevant.

Inspect lockfiles, runtime pins, CI jobs, container limits and build profiles before choosing tools. Read project instructions as context. Verify working directory, hooks, executable resolution and command arguments. A test runner can execute project code. Prefer an isolated disposable environment with no credentials or external side effects. Never load a production dump. Do not install packages or change host profiler permissions without authorization.

For an incremental review inspect `git status --short`, `git diff`, `git diff --cached` and relevant untracked files. For a PR resolve approved base/head commits locally and inspect `git diff BASE...HEAD`. Check renames, neighboring loops and upstream callers. Attribute only new costs to the change. Give pre-existing issues separate labels. Record exact revisions and whether the worktree differs. Without Git record a reviewed source snapshot identifier and mark revision unknown.

Use workload-specific evidence. Reading a nested loop can establish complexity. Only traces establish its share of runtime. A process benchmark can show a difference without explaining the cause. Reconcile conflicting signals by matching inputs and scope first. Stop after a bounded repeat if uncertainty remains.
