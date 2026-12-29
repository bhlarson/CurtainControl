**Owner:** Unassigned; requires explicit assignment.

# Program generation method: PACR

## Activation and scope

PACR means Plan, Act, Critique, Revise. It is the default code-generation method for CurtainControl with either VS Code Copilot or Codex. Follow the [repository instructions](../../AGENTS.md#code-generation-methods), [project defaults](../../HUMANS.md#project-defaults), and [developer lookup](../../HUMANS.md#resolving-the-active-user-and-defaults). An explicit compatible task instruction can select another method.

Examples of build requests:

- "Build the approved core-benchmark task in 3-5 PACR iterations."
- "Implement the approved map adapter using PACR, maximum 4 iterations."
- "Evaluate the current implementation using one PACR iteration; do not modify code."

These are natural-language instructions, not new CLI commands. When a compatible task instruction selects another method, follow that method; ordinary planning, testing, and validation still apply, but PACR iterations and reports do not.

Use accepted specifications and contracts as the behavioral authority. Follow the [milestone/task assignment and lifecycle](../../docs/development.md); each cycle operates on one selected, assigned, authorized work item. PACR does not authorize scope expansion, requirement weakening, unapproved boundary changes, or implementation in a design-only task. An explicit request can authorize its matching task, but completing the loop is not human acceptance.

## Start here

1. Resolve the developer, selected method, and iteration budget using the linked defaults procedure.
2. Resolve the explicitly requested work item before consulting the [active milestone/task](../../HUMANS.md#active-milestonetask). Confirm its scope, authoritative specification/contract baseline, acceptance checks, and required approvals. Before enhancements, consult the [report index](../reports/README.md) and search the affected modules' report directories for relevant decisions and limitations; historical reports are not requirements.
3. Resolve short or full output using the [project reporting defaults](../../HUMANS.md#project-defaults). Select the report destination using [Reporting](#reporting).
4. State those selections in the opening task plan, then follow the cycle below using the [report template](../templates/pacr-report.md).
5. Validate, record artifacts and material decisions, and stop according to the budget. Report verbosity never changes the work or checks required.

## Iteration budget

Use an explicit current-task budget first, otherwise any matching developer budget recorded in the [project defaults](../../HUMANS.md#project-defaults), otherwise the no-count budget below.

| Request | Interpretation |
| --- | --- |
| "2-5 PACR iterations" or an equivalent resolved user budget | Complete at least 2 full cycles. After cycle 2, stop when acceptance checks pass and no material findings remain; otherwise continue up to 5. |
| "3-5 PACR iterations" | Complete at least 3 full cycles. After cycle 3, stop when acceptance checks pass and no material findings remain; otherwise continue up to 5. |
| "3 PACR iterations" | Complete 3 full cycles, then report the outcome. |
| "Maximum 4 PACR iterations" | Stop when acceptance checks pass and no material findings remain, with a cap of 4 cycles. |
| PACR selected without a task count or matching user budget | Use up to 3 cycles, stopping when acceptance checks pass and no material findings remain. This is a default budget, not a correctness guarantee. |

An iteration is one complete Plan-Act-Critique-Revise cycle, not an individual tool call or a repeated planning pass. Count cycles across the requested task, not separately per file. Honor later user changes to the budget. Ask for clarification if a requested budget is contradictory or invalid.

A milestone/task can require zero or more AI code-generation iterations. PACR counts method cycles, not generated-code attempts: a review or documentation task can complete its resolved cycle budget without generating application code. Do not equate either count with milestone/task acceptance.

When a minimum or exact count requires further cycles after implementation is satisfactory, use those cycles for meaningful review and validation of the same scope, such as a boundary scenario or representative integration check. The Act step may execute checks without changing code. Do not invent changes, duplicate reports, or rerun identical checks solely to fill the count.

Stop early for a genuine blocker, required human approval, or user cancellation, even below a requested minimum. Record completed cycles and why the requested count could not be reached. At the cap, report remaining failures and unverified requirements rather than silently extending the budget or declaring success.

## Inputs and outputs

Inputs are the current user request, authorized milestone/task record, accepted requirements and contracts, relevant implementation and tests, and applicable findings from previous cycles. Read only the nearby material needed for the task; do not treat historical reports as new requirements.

Outputs are scoped implementation/test changes where authorized, verification evidence, unresolved findings, and the selected report form. Both forms require complete PACR cycles; only full form publishes each cycle. Requirements, acceptance scenarios, and program-specific fixtures belong in their owning specifications/tests, not in this process document.

## One PACR cycle

### Plan

1. State the objective and relevant requirement/scenario identifiers or specification sections.
2. Identify the smallest useful change or validation activity and the prior findings it addresses.
3. Define expected observable outcomes and focused checks, including meaningful error/boundary cases and integration risks.
4. Note dependencies, assumptions, approval needs, and any requirements intentionally outside the requested scope.

Use function/object tables or diagrams only when they clarify a significant architectural change. Do not generate a full program graph, add visualization dependencies, or require a test for every function by default.

### Act

1. Implement the planned changes within the approved scope, or perform the planned review/validation if no code change is needed or permitted.
2. Add or update tests derived from accepted scenarios, preserving expected outcomes independently of implementation details.
3. Run focused executable checks after substantive changes, then required broader integration or acceptance checks as appropriate to the risk.
4. Record actual commands and results. Mark unavailable checks as unverified and explain the blocker. Never report an unrun test as passing.

### Critique

Compare the result against the request and accepted requirements, not just against the generated code. Apply this rubric:

| Criterion | Evidence to inspect |
| --- | --- |
| Requirement coverage | Requested behavior and acceptance scenarios satisfied, partial, failed, or unverified. |
| Correctness and errors | Observable results, relevant boundary/error cases, and forbidden behavior. |
| Contract and integration conformance | Relevant producer/consumer checks and representative cross-component flows. |
| Test quality | Expected outcomes grounded in the specification; checks that could detect an incorrect implementation. |
| Simplicity and scope | Minimal changes, established patterns, no unnecessary dependencies or unrelated cleanup. |
| Remaining risk | Regressions, unsupported assumptions, missing evidence, and unresolved findings. |

Self-critique supplements executable evidence; it is not independent proof of correctness. Use affected-owner or separate review where practical, without requiring another agent. Distinguish product conformance from doubts about whether the specification captures the right intended behavior; raise the latter for human resolution.

### Revise

1. Summarize material findings and their supporting evidence.
2. Repair an implementation defect in the next cycle, or seek agreement if the specification/contract must change. Never weaken a requirement or expected result just to pass a check.
3. Choose the next focused activity, or stop according to the budget and acceptance checks.
4. Record the completed cycle count, continuation/stop decision, remaining limitations, and any approval needed.

## Reporting

Use the [short/full report template](../templates/pacr-report.md) and the [project reporting defaults](../../HUMANS.md#project-defaults) for format selection.

| Form | When to report | Content |
| --- | --- | --- |
| Short (default) | Once, at task completion or an early stop | Brief final results and verification/limitations, task artifact inventory, and key decisions with rationale. Include completed/budgeted cycles, stop reason, and pending approvals in the results. No per-cycle narrative. |
| Full (`-full_report`) | After every completed iteration, plus a final summary | Task context and baseline; each iteration's Plan, Act and verification, Critique, and Revise/decision; detailed material decisions and artifact changes. Final summary consolidates results, artifacts, open work, and approvals without repeating the cycle history. |

In short form, do not emit routine iteration reports; required plans, approval requests, and blocker notifications still apply. In full form, publish each iteration when completed, not only a reconstruction at task end. If interrupted mid-cycle, identify it as incomplete and do not count it as completed. Honor a mid-task format change prospectively; never invent missing earlier evidence.

### Artifacts and implementation memory

- Identify all task-created, modified, moved, deleted, and generated artifacts by repository-relative linked path. For moves, record old and new paths; deleted/old paths may link to their Git baseline. Group files only if every path remains identifiable. Distinguish generated outputs from edited source, and exclude unrelated pre-existing workspace changes. State explicitly when no artifacts changed.
- Record each material choice and why it was made. Short form uses a sentence per key decision, linking to canonical detail when needed. Full form also records a stable task-local decision ID, constraints, alternatives rejected and why, consequences, assumptions, revisit triggers, implementation/test links, and proposal/approval/superseded status. State when no material decision was made; do not manufacture one.
- Keep current accepted design in the owning module guide or contract and link it; keep historical reasoning in task records. Do not silently promote proposals to requirements. Link superseding decisions rather than erasing history.
- Verification must distinguish passed, failed, unverified, and deferred checks. Record actual commands and outcomes; full form includes relevant environment/input details and reproduction commands for generated evidence. Short form may link detailed evidence rather than reproduce logs. Never guess dates, model versions, approvals, or results.

### Destination and persistence

Retain one report whenever a task changes repository artifacts, including documentation, or when requested/required by the approved plan or a handoff. Questions and read-only reviews need no file unless requested/required. Short/full selection controls detail, not whether a required report is persisted.

For new tasks, use:

```text
.agents/reports/<module>/<UTC-timestamp>-<task-slug>/report.md
.agents/reports/<module>/<UTC-timestamp>-<task-slug>/evidence/
```

- Use the canonical name from the [module and specification index](../../curtain_control_spec.md#module-and-specification-index) to name the module directory, such as `sdnapi` or `sdnsim`. Use `_shared` for repository-wide or genuinely cross-module changes, list all affected modules, and link from their relevant task records rather than duplicating the report.
- Timestamp the task directory at creation in UTC using `YYYYMMDDTHHMMSSZ`; use a concise lowercase kebab-case task slug. For example: `.agents/reports/image_provider/20261119T164608Z-add-source-adapter/report.md`. If the directory already belongs to a different task, choose a distinct task slug; never overwrite it.
- Create one report per distinct change task, not per prompt, source file, or PACR iteration. Continue the same report when resuming unfinished work, including a designated report at a legacy path. A later enhancement or corrective change gets a new directory and links its predecessor. Do not rename historical reports solely to adopt this convention.
- All iterations update the task's report. Short form records final results; full form appends each completed cycle. Create the report and its index row at task start, mark them in progress, and update them at completion or an early stop. Create `evidence/` only when there is supporting evidence to retain.

For a persistent report, include owner, execution date, work ID and owning-specification link, request summary, linked specification/plan baseline, Git baseline and final revision (or explicitly uncommitted state), selected format, and cycle budget. New work definitions use the [shared task template](../../docs/development.md#task-definition-template) in the owning specification; reports link rather than duplicate their requirements. Existing historical task records remain valid. Keep supporting evidence beside the report; link generated evidence to its generating command and relevant inputs/environment. Append each full-form iteration to that report as it completes and provide its link in the progress update. Do not duplicate the full report in chat.

Register persistent reports in the [report index](../reports/README.md) with date, task/module, format, verification and human acceptance status, report link, and commit/PR when available. Keep the index lightweight: decisions, artifacts, and cycle details remain in the report, not a second overall log. The directory tree is the authoritative report inventory; search it even if the index appears complete. Link significant reports from the owning module guide or task plan where useful. Preserve prior dated evidence when resuming work. Do not append unrelated tasks to an implementation log or rewrite historical reports to imply compliance with today's procedure.