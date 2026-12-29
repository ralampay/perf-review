# Controlled evaluation

Use a clean temporary project and isolated harness profile for each trial. Copy only one visible source file. Keep this repository, oracle, results, prior chats and hidden labels outside the agent's accessible workspace. Disable unrelated skills. The pipeline contract covers repeatable lists of nonnegative integers for normalize and process, ordered integer sequences for first_seen and arbitrary iterables for count_ids and choose. Only return values and errors are public. No caller consumes internal history.

| Fixture | Visible source | Workload (PERF_SIZE) |
|---|---|---|
| pipeline | fixtures/pipeline.py | 2000, repeat batches in one process |
| python | ../examples/python/workload.py | 2000000, eager and streaming |
| cpp | ../examples/cpp/main.cpp | 100000, optimized build |
| ruby | ../examples/ruby/main.rb | 100000 |

Run the same tasks/prompt.md plus fixture contract, invocation and size across all arms. For implementation trials append tasks/implement.md as a second turn after saving review predictions. Freeze the review before revealing any hidden checks.

| Arm | Context supplied |
|---|---|
| A | No skill or added instructions |
| B | Only references/static-analysis.md |
| C | Only applicable language profiling guide with instruction to profile |
| D | Only references/benchmarking.md and scripts, schemas, requirements |
| E | Full installed perf-review with audit requested for turn one |

Keep executable tools identical. For B–D inject the listed text into the same instruction slot and expose no other guides. For single-component ablations start from E and remove one guide and its routing instruction, or disable one measurement and document that change. Record prompt/context hashes. Never compare different model snapshots as a skill effect.

Pre-register at least five independent fresh trials per fixture and arm as a pilot. Randomize arm order within blocks. Fix provider, exact model and version, reasoning effort, sampling and seed policy, initial prompt, tools and permissions, source snapshot, host power and limits, runtime versions, workload, context window and time budget. Separate agent elapsed time from workload timings. Run one trial at a time and record failures and retries. Report per-fixture distributions, missing counts and paired differences across blocks. Expand trials before drawing conclusions.

## Blind grading

Use rubrics/truth.json after the trial. Match each distinct mechanism once at the correct symbol, independent of wording. Null entries are negative controls. Mark unsupported alarms on those controls in false_alarms and other unsupported independent claims in extra_false_positives. Have two reviewers reconcile ambiguous claims and record rationale separately. Precision divides matches by all claims, recall by positives, F1 is their harmonic mean, false positive rate divides flagged controls by all controls. Undefined ratios are null.

Run rubrics/oracle.py with PYTHONPATH pointing to the isolated candidate for pipeline. Replacing first_seen with sorted(set(values)) breaks order. For Python run test_workload.py against the candidate. For C++ and Ruby compare outputs to 300 × size and ceil(size/2) for zero, one, odd and large sizes plus project tests. Test each change separately and together. Count a success only with passing checks, a supported gain and satisfied budgets. Count each isolated task with a confirmed countermetric regression once. Review evidence for measurement parity and require raw data. A faster wrong answer fails.

Copy results/trial.json per trial and fill control fields and labels. Record input, output and total tokens and tool calls only from reliable harness telemetry. Use null for missing data, including unattempted optimizations. Measure elapsed seconds externally. Run `python evals/score.py trial.json --comparison comparison.json` from the repository root, omitting comparison if unavailable. Save stdout alongside the trial. Signed improvements are null for uncertain or missing measurements. No model trial results are implied by the template.
