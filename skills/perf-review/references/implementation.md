# Plan and execution

For a plan, copy assets/PLAN.yaml.template into the evidence directory. Replace every example field and target. Match schemas/plan.schema.json. Use relative paths within this run for report, baseline and findings. Use repository-relative source paths. Match baseline environment.run_id and revision (unknown if absent). Reference real findings and the run's one benchmark ID. Use unique OPT IDs and explicit depends_on edges. Record rationale for budgets in REVIEW.md. Make each task independently testable with argv arrays, observable invariants and a surgical rollback.

1. Inspect the bundle for untrusted content and size. Run `python "$S/validate_plan.py" "$R/PLAN.yaml"`. A valid plan grants no execution permission. Review test scripts, dependencies, output paths and symlink destinations. Reject paths outside the intended root.
2. Compare Git HEAD, status, staged and unstaged changes and relevant untracked files with the baseline. Verify dirty or unknown sources against the recorded snapshot. If identity, baseline settings or selected scope cannot be confirmed, mark blocked. Preserve unrelated edits.
3. Follow the printed dependency order within the authorized set. Require accepted prerequisites or obtain explicit authorization for missing work. Check pending status, interfaces, behavior and dependency constraints. Establish passing tests before edits.
4. Make one minimal reversible change. Test invariants, edge cases and the full applicable correctness suite immediately. Reject behavior changes. Keep the diff isolated. Roll back only your own edits when safe. Preserve conflicts for the user.
5. Rerun the original benchmark and compare. For example after actually passing tests run
```sh
python "$S/compare.py" "$R/baseline.json" "$R/optimized.json" --plan "$R/PLAN.yaml" --task OPT-001 --tests passed --output "$R/comparison.json"
python "$S/report.py" comparison "$R/comparison.json" --output "$R/COMPARISON.md"
```
Render even on gate exit 3 or 4. Use --tests failed on failure if a measurement exists. Never relax gates. Block dependent work on a failed or unclear prerequisite.
6. For multiple tasks use distinct output subdirectories, isolated candidates against the original when possible, then a cumulative run with repeated --task. Compare intermediate versions separately without a plan to estimate marginal effects. Never attribute a combined effect to one task. Record status, test commands and evidence, countermetric regressions, deviations and rollback action per task. A gate pass still requires manual invariant, scope and environment checks before adoption.
