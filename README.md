# perf-review

An [Agent Skill](https://agentskills.io/specification) for reviewing performance, measuring real workloads and handing a verified optimization plan to a coding agent. The default audit leaves application source unchanged. Only an explicit implementation or optimization request authorizes code changes.

## Features

- Review a repository, symbol, staged diff or pull request for CPU, memory, database, concurrency and I/O costs.
- Keep static observations, profiles, controlled experiments and uncertain claims separate.
- Collect raw process measurements and compare candidates against predeclared budgets.
- Validate portable YAML tasks, dependencies and evidence links before implementation.
- Reproduce a measured example or run a controlled evaluation of the skill itself.

## Example review output

> **PERF-001 · All squares retained until sum**  
> `examples/python/workload.py:7–9` · memory · medium severity · high confidence  
> The list keeps every square alive until reduction. Stream the values into sum and check exact integer results, including empty ranges.

In the [saved example](examples/reports/COMPARISON.md), median peak RSS dropped from 95,008,768 to 20,631,552 bytes. Median elapsed time moved from 99.50 to 82.27 ms, but variability made the runtime gate inconclusive. **The overall task remained inconclusive.** These are local process measurements on Linux and CPython 3.14.3, with two million integers per launch. [Reproduction details](examples/README.md) · [Raw baseline](examples/reports/baseline.json) · [Raw candidate](examples/reports/optimized.json)

## Supported programming languages

The workflow applies to any language with a reviewable source path and reproducible workload. Specialized notes cover C and C++, Python, Ruby, Rails, Rust, Go, JavaScript and TypeScript, and PyTorch. Other stacks use project-native tools and the same evidence format.

## Supported agent harnesses

Each path below is a **parent directory**. Install the complete `perf-review/` directory beneath it. Links point to official documentation. These are documentation-based integrations. Interactive discovery, permissions and command execution have not been tested in the six clients.

| Harness | Project parent | User parent | Invocation example |
|---|---|---|---|
| [Codex CLI](https://developers.openai.com/codex/skills/) | `.agents/skills` | `~/.agents/skills` | Explicit mention `$perf-review audit src/` |
| [OpenCode](https://opencode.ai/docs/skills/) | `.opencode/skills` | `~/.config/opencode/skills` | Natural language `Use perf-review to review my staged diff.` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills` | `~/.claude/skills` | Native slash command `/perf-review benchmark the import job` |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-skills) | `.github/skills` | `~/.copilot/skills` | Natural language `Use perf-review to audit the current PR.` |
| [Cursor](https://cursor.com/docs/context/skills) | `.cursor/skills` | `~/.cursor/skills` | Natural language `Use perf-review to inspect request allocations.` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.gemini/skills` | `~/.gemini/skills` | Natural language `Use perf-review to profile this Python job.` |
| Other Agent Skills clients | Documented project skill root | Documented personal root if available | Ask the agent to use perf-review or load SKILL.md directly if supported. |

Cursor support is provisional. Its documentation URL redirected to a successor guide listing Cursor compatibility directories. Check discovery in your installed build. Copilot paths target CLI, and support in other Copilot surfaces varies. Codex uses `/skills` for selection. Gemini CLI uses `/skills` for management and may request approval on activation. Natural-language requests depend on tool access and agent selection. No universal slash command or generic filesystem root is assumed.

## Architecture and workflow

[SKILL.md](skills/perf-review/SKILL.md) selects the operation. [References](skills/perf-review/references/) load by symptom and stack. [Scripts](skills/perf-review/scripts/) handle repeatable measurements and validation. [Schemas](skills/perf-review/schemas/) define records and [assets](skills/perf-review/assets/) provide writing templates. The agent inspects code, selects safe workloads, interprets evidence and edits only within authorized scope.

```text
inspect → review → design workload → baseline → profile → prioritize → plan
                                                                       ↓
                                            verify ← test ← authorized task
```

## Requirements

- An Agent Skills client for orchestration. Static review needs only file access.
- Python 3.10+ for helpers. Environment capture and benchmark execution use the standard library. Install jsonschema for benchmark rendering and comparison, plus PyYAML for plans and the demo.
- Git for revision metadata. Optional runtime and profiler dependencies depend on the project. Node and npx are needed only for the skills CLI installation method.

## Quick start

From this checkout use a virtual environment. Shell examples use POSIX syntax.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r skills/perf-review/requirements.txt
python -m unittest discover -s tests -v
python examples/python/demo.py
```

The demo prints a new run path. Read COMPARISON.md even if the process exits 3 or 4. Results depend on your machine. On Windows use the venv's Scripts/python.exe and adapt shell paths. Run your agent with access to the same Python environment.

## Installation

### Skills CLI

Once the repository is available on GitHub, run from the target project and select your agent in the installer.

```sh
npx skills add ralampay/perf-review --skill perf-review
npx skills add ralampay/perf-review --skill perf-review -g
```

Choose one scope. Add `-p` for explicit project scope. For a local development checkout, including before publication, use an absolute directory.

```sh
npx skills add /absolute/path/to/perf-review --skill perf-review -a codex -p
```

The [skills CLI](https://github.com/vercel-labs/skills) may use a shared directory or links. Local discovery, installation and removal were exercised in a temporary directory with CLI 1.13.0. Hosted installation requires a reachable remote. Install the Python requirements from the installed skill directory if you do not already have them.

### Manual Git or local installation for every harness

For a remote checkout after publication, clone outside the target project.

```sh
git clone https://github.com/ralampay/perf-review.git "$HOME/perf-review-source"
SOURCE="$HOME/perf-review-source"
```

For local development set `SOURCE` to the absolute path of this repository instead. To pin a clean dedicated clone, use `git -C "$SOURCE" switch --detach "$REF"` with REF set to a verified release tag or full commit SHA before copying. No release tag is assumed.

From the target project choose one parent from the table above. For example use `PARENT=.claude/skills` for project Claude Code or `PARENT="$HOME/.gemini/skills"` for personal Gemini CLI. For any other client substitute its actual skill root.

```sh
PARENT=.agents/skills
DEST="$PARENT/perf-review"
mkdir -p "$PARENT"
test ! -e "$DEST" && test ! -L "$DEST" && cp -R "$SOURCE/skills/perf-review" "$DEST"
test -f "$DEST/SKILL.md"
python -m pip install -r "$DEST/requirements.txt"
```

Skip copying if a destination already exists and inspect it before updating. On platforms without these shell tools copy the folder with a file manager. Restart the client or refresh its skill list. Avoid installing duplicate names in multiple discovery roots.

## Updating

For CLI-managed installs run `npx skills update perf-review -p` or `npx skills update perf-review -g`. Review local modifications first. For a local path install repeat the add command from the updated checkout if the installer cannot track updates.

For a manual copy use the original SOURCE and DEST. On a tracking branch run `git -C "$SOURCE" pull --ff-only`. For pinned installs fetch tags and select the next reviewed ref in the dedicated clone. Move the old perf-review folder outside discovery roots as a backup, repeat the copy and dependency installation, and restart. Verify the new skill before discarding the backup. Use these same steps for each parent in the table.

## Uninstallation

Use `npx skills remove perf-review` for a CLI project install or `npx skills remove perf-review -g` for a global one. Review linked agents first. For manual installs move only the chosen parent's perf-review child out of the discovery path. Remove a symlink itself if linked. Restart the client. Project evidence and shared dependencies are separate and remain untouched.

## Usage

These are prompts, independent of client-specific invocation syntax.

| Scope | Prompt |
|---|---|
| Repository | Use perf-review to audit the entire repository for batch throughput. |
| File | Review src/parser.cpp for unnecessary allocation. No changes. |
| Symbol | Review Index.lookup and its callers for repeated work. |
| Rails | Audit ReportGenerator#call with synthetic rows in the test database. |
| Diff | Review only staged Git changes and callers affected by them. |
| Pull request | Review the local PR head against origin/main at the merge base. |
| Python | Profile python worker.py with the synthetic queue fixture. |
| C++ | Benchmark the release build of build/copy with PERF_SIZE=100000. |
| PyTorch | Review training memory and distinguish reserved CUDA memory from live tensors. |
| Planning | Generate PLAN.yaml from this run's findings and baseline. |
| Handoff | Validate this run bundle and explain OPT-001 in the new harness before editing. |
| Implementation | Implement only OPT-001 from this PLAN.yaml. Preserve public behavior. |
| Verification | Verify OPT-001 against the saved baseline and original gates. |
| Regression | Compare main and candidate using identical release builds and the same workload. |

### End-to-end agent example

1. Install from a local checkout using the CLI command above in a disposable project with a synthetic import job. Install the requirements. Start the agent there.
2. Ask `Use perf-review to audit the importer on our 100k-row fixture. Target 25% less peak RSS with at most 5% slower runtime. No edits.`
3. Inspect the evidence and budgets. If OPT-001 exists and is independent, ask `Implement only OPT-001 from the generated PLAN.yaml, run tests and repeat the benchmark.`
4. Ask `Verify OPT-001 independently in a fresh candidate directory using the original inputs. Explain each gate in COMPARISON.md.` Keep uncertain results open. The percentages here are illustrative targets.

## Operating modes

| Mode | Responsibility |
|---|---|
| review | Static review only |
| profile | Collect diagnostic evidence independently |
| benchmark | Design or reuse a workload and record a baseline |
| audit | Default inspection through measurement, profiling and planning |
| plan | Turn existing evidence into validated tasks |
| implement | Execute explicitly selected tasks and check each change |
| verify | Repeat measurements, test and evaluate gates |
| regression | Compare isolated revisions or implementations |
| optimize | Explicitly authorized audit, plan, implementation and verification |

## Generated artifacts

Only applicable files are created in `.perf-review/runs/<UTC>-<commit-or-unknown>-<nonce>/`.

| Operation | Files |
|---|---|
| Review | REVIEW.md, findings.json |
| Profiling | PROFILE.md, profiles/ |
| Benchmarking | environment.json, benchmarks/ for drivers, baseline.json, BENCHMARK.md |
| Planning | PLAN.yaml |
| Verification or regression | optimized.json, comparison.json, COMPARISON.md and baseline if newly measured |

Keep runs private. Use synthetic inputs. Review commands and resolved database destinations before execution. Scripts inherit process privileges and environment. Run inside an isolated environment without secrets. The runner discards child streams and omits argv from JSON. Supply only reviewed public metadata and document safe reproduction commands separately. Never share raw heap dumps or traces containing application data.

## Benchmark methodology

The [protocol](skills/perf-review/references/benchmarking.md) covers functions, services, components, requests, batches, concurrency and revisions. By default the runner discards three warmups and records ten fresh process launches. It collects wall time, available child CPU and peak RSS, and optional throughput. Profiler measurements stay separate. Allocation, GC, database, disk, request quantiles and GPU metrics require independent instrumentation.

Summaries include mean, median, extremes, sample SD and CV. Markdown includes an optional distribution-free median interval under independence assumptions. Missing data and zero baselines do not yield percentage claims. A positive improvement always favors the candidate. For lower costs use 100 × (baseline − candidate) / baseline, reversing the sign for throughput. The comparison suppresses direction for noisy or overlapping observations. Gates check the whole observed range against the target. No composite score is used.

## Implementation plan format

[Example PLAN.yaml](examples/reports/PLAN.yaml) follows the [versioned JSON Schema](skills/perf-review/schemas/plan.schema.json). Each task records findings, scope, dependencies, steps, invariants, argv tests, benchmark ID, targets and rollback. Transfer the sanitized **whole run directory**, source revision and workload recipe for another agent. Reconfirm local source identity and inspect each test command. Validation never executes the plan.

```sh
S="$PWD/skills/perf-review/scripts"
python "$S/validate_plan.py" examples/reports/PLAN.yaml
python "$S/report.py" comparison examples/reports/comparison.json
```

Schema 1.0 uses a single baseline workload per plan. Use separate bundles for independent workloads. Gate operators support minimum improvement and maximum tolerated deterioration in either metric direction. The implementation guide describes [task selection and verification](skills/perf-review/references/implementation.md).

## Configuration

From the checkout try a standalone measurement. Use an absolute installed script directory elsewhere.

```sh
S="$PWD/skills/perf-review/scripts"
R=$(python "$S/environment.py" --init)
python "$S/benchmark.py" --environment "$R/environment.json" --workload squares-v1 \
  --size 2000000 --seed 42 --warmups 3 --iterations 10 --timeout 60 --items \
  --output "$R/baseline.json" -- python examples/python/workload.py eager
python "$S/report.py" benchmark "$R/baseline.json" --output "$R/BENCHMARK.md"
python "$S/benchmark.py" --workload squares-v1 --size 2000000 --items \
  --output "$R/optimized.json" -- python examples/python/workload.py streaming
python "$S/compare.py" "$R/baseline.json" "$R/optimized.json" --output "$R/comparison.json"
python "$S/report.py" comparison "$R/comparison.json" --output "$R/COMPARISON.md"
```

Use --help on any script. PERF_SIZE defaults to 1 and PERF_SEED to 42. The driver must consume them. Use --items only if size equals completed items. The default ID is BENCH-001. Supply --metadata with a JSON file of public strings for runtime, compiler, flags, dependencies, gpu and conditions to environment.py and both benchmark runs. Missing build fields remain null. Ensure consistent inputs yourself.

For instrumented drivers, repeat `--collect metric:method:scope` to capture numeric counters via PERF_METRICS_FILE. See the [driver protocol](skills/perf-review/references/benchmarking.md#instrumented-driver-protocol) for units and latency sample requirements.

## Language-specific profiling dependencies

Use installed project tools first. All profilers are optional.

| Stack | Tools and alternatives |
|---|---|
| C/C++ | GNU time, perf, Massif, Heaptrack, ASan/LSan, Google Benchmark |
| Python | cProfile, tracemalloc, timeit, Memray, py-spy, pytest-benchmark |
| Ruby/Rails | GC.stat, ObjectSpace, memory_profiler, StackProf, benchmark-ips, ActiveSupport notifications |
| Rust | Criterion, perf, DHAT, Heaptrack |
| Go | go test benchmarks, benchmem, pprof |
| JavaScript/TypeScript | Node CPU profiler, heap snapshots, memoryUsage, performance hooks |
| PyTorch | torch.profiler, torch.utils.benchmark, CUDA memory statistics |

## Evaluation framework

[Evaluation instructions](evals/README.md) define no-skill, static, profiling, benchmarking and full-skill trials. A separate rubric, correctness oracle and Python scorer track findings, false alarms, performance, correctness and available telemetry. [Research notes](RESEARCH.md) identify design references.

## Limitations

- Fresh launches include startup and may inherit an RSS floor. They cannot establish request tail latency, exact live heap or whole-tree memory.
- CPU and RSS depend on OS support. Windows timeouts target the direct child only. Avoid workloads that detach processes.
- Compatibility checks compare recorded fields. They cannot detect hidden state, prove equivalent commands or validate a caller's test claims.
- A matching benchmark ID or valid YAML never authorizes execution. Review scope, commands, paths, secrets and database isolation manually.
- CLI examples assume a shell and permissions to run scripts. Restricted clients may support review only. Vendor integrations and non-Linux CI remain unverified locally.

## Troubleshooting

| Symptom | Action |
|---|---|
| Skill absent | Check parent path, SKILL.md capitalization, workspace trust, duplicate names and restart. |
| Import error | Install the included requirements into the interpreter the harness uses. |
| Existing output | Choose a new run or candidate directory. Files are created exclusively. |
| Noisy measurements | Inspect sample order, isolate host load, lengthen work and repeat both sides. |
| Invalid plan | Check relative paths, source SHA, run IDs, metric names, task DAG and evidence links. |
| Workload failure | Reproduce safely in isolation. Failed launches produce no partial benchmark. |

Exit 0 indicates successful execution or passed requested gates. Exit 1 covers execution or validation errors, 2 invalid CLI usage, 3 rejection or failed correctness and 4 blocked or inconclusive task evaluation. Ungated comparisons are descriptive.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for tests, validation and evidence requirements.

## License

[MIT](LICENSE)
