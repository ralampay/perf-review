# Choosing a change

Rank by demonstrated user impact, then frequency, confidence, effort, correctness risk and maintenance cost. State the evidence that breaks ties. For an unmeasured hazard propose a measurement first. If observed impact is negligible, leave readable code alone.

Prefer eliminating redundant work, then reducing complexity, then tuning constants. Compare realistic alternatives on complexity, readability, portability, dependency footprint, ownership and failure modes. Identify the smallest reversible change, invariants, countermetrics and how to detect a shifted bottleneck. State the expected direction and mechanism. Give percentages as observed values or explicitly agreed targets only.

Set gates before trying candidates. Derive the minimum useful improvement from a budget and confirm that repeat baseline variation permits resolving it. Add tolerances for costs that might grow. When no budget exists, propose justified targets for review and keep implementation blocked until agreed. Leave tasks empty when nothing is actionable.
