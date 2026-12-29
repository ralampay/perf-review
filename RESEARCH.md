# Compatibility and design notes

Checked the [Agent Skills specification](https://agentskills.io/specification), [reference validator](https://github.com/agentskills/agentskills/tree/main/skills-ref), [skills CLI](https://github.com/vercel-labs/skills) and vendor documentation linked in the README. The portable entry point uses name, description and license, with scripts, assets and selectively read references beneath it. No vendor-only hooks, execution permissions or proprietary agent protocol are assumed.

The following public SKILL.md files were inspected as design references. Their content is governed by their respective repositories. No third-party skill files are bundled.

| Reference | Observed approach | Decision here |
|---|---|---|
| [mgiovani/ai-arsenal · review-perf](https://github.com/mgiovani/ai-arsenal/blob/HEAD/skills/review-perf/SKILL.md) | Scope selection, source locations, static-only assessment, consolidated report with reconciled counts | Preserve a distinct static mode and link claims to machine-readable evidence. |
| [JayRHa/agent-skills · performance-profiler](https://github.com/JayRHa/agent-skills/blob/HEAD/performance-profiler/SKILL.md) | Baseline, profiling and repeat measurement with a timing helper and regression checks | Separate measured launches from instrumentation and test the gates independently. |
| [magnus919/agent-skills · performance-optimization](https://github.com/magnus919/agent-skills/blob/HEAD/performance-optimization/SKILL.md) | User outcomes, countermetrics, controlled changes, evidence records and targeted references | Require a reversible experiment and keep uncertain outcomes visible. |
| [wshobson/agents · python-performance-optimization](https://github.com/wshobson/agents/blob/HEAD/plugins/python-development/skills/python-performance-optimization/SKILL.md) | Python profiling concepts, basic timing and separately linked detailed patterns | Load runtime-specific instructions only for detected stacks. |

The evaluation in evals/ addresses a separate question from application speed. It compares agent decisions, resource use and correctness across controlled configurations. The review of reference instructions was qualitative. No comparative efficacy ranking was measured.
