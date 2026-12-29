**Owner:** Unassigned; shared template stewardship requires affected-developer review.

# PACR report template

Use the form selected by the [project reporting defaults](../../HUMANS.md#project-defaults), following the [PACR reporting rules](../methods/pacr.md#reporting). Replace placeholders; omit inapplicable optional details. These are output structures, not additional workflow steps.

## Short form (default)

### Final results

- Outcome: <request summary, delivered behavior, acceptance coverage>.
- Verification: <actual commands and outcomes, or linked evidence; failures, unverified/deferred checks and reasons>.
- Status: <completed cycles / budget; stop reason; remaining work and human approvals>.

### Artifacts changed

| Artifact (linked path) | Change | Purpose |
| --- | --- | --- |
| <path; old -> new for a move> | <Created / Modified / Moved / Deleted / Generated> | <behavior, requirement, or evidence> |

### Key decisions

- <Choice and reason; canonical design/decision link when applicable; unresolved assumption or revisit condition if material>.

## Full form (-full_report)

### Context

- Owner/date: <responsible developer; execution date>.
- Work: <milestone/task ID and owning-record link; parent milestone if applicable>.
- Request/scope: <objective, exclusions, approved plan and required approvals>.
- Baseline: <linked specifications/contracts and relevant revision; Git starting commit; pre-existing changes excluded>.
- Execution: <PACR budget; full format; report/evidence location; model/version only if reliably available>.
- Acceptance checks: <observable expected outcomes and relevant requirement/scenario IDs>.

### Iteration <number> - <objective>

Publish this block after each completed cycle. Reference existing artifact paths and decision IDs instead of repeating their full descriptions.

| Stage | Record |
| --- | --- |
| Plan | <requirements, prior findings addressed, expected outcomes, focused checks, dependencies/assumptions> |
| Act and verification | <changes or review activity; actual commands, results, evidence links; relevant environment/inputs> |
| Critique | <coverage, correctness/errors, integration, test quality, simplicity/scope, remaining risk; evidence for material findings> |
| Revise/decision | <findings resolved/open; next action or stop reason; completed count/budget; approvals needed> |

#### Artifact changes this iteration

| Artifact (linked path) | Change | Purpose/requirement | Verification/evidence |
| --- | --- | --- | --- |
| <path; old -> new for a move> | <Created / Modified / Moved / Deleted / Generated> | <why> | <check/evidence; generator command and input/environment link for generated outputs> |

#### Material decisions

- ID/status: <D-001; proposed / approved with approval reference / superseded by ID>.
- Choice/context: <decision, constraints and assumptions>.
- Alternatives/rationale: <meaningful alternatives and why rejected>.
- Consequences: <tradeoffs, compatibility/invariants future enhancements must preserve>.
- Revisit when: <condition that would justify changing the decision>.
- References: <canonical design/contract, implementation, tests, and supporting evidence>.

### Final summary

- Results: <original objective, delivered behavior, requirement coverage, completed cycles/budget and stop reason>.
- Verification: <passed/failed/unverified/deferred checks; evidence links and reproduction commands; remaining limitations>.
- Artifacts: <consolidated task inventory, linking iteration rows where useful; final revision or explicitly uncommitted state>.
- Decisions/handoff: <key decision IDs, open risks/assumptions, next steps and triggers, approval/acceptance still pending>.

## Persistent-report wrapper (either form)

When the [persistence rules](../methods/pacr.md#destination-and-persistence) require a file, use the location and header below.

For a new task, use `.agents/reports/<module>/<YYYYMMDDTHHMMSSZ>-<task-slug>/report.md` (UTC); use `_shared` for cross-module/repository-wide work. Keep one report through all iterations and resumptions; later distinct tasks create a new report linking prior work. Store supporting files in an adjacent `evidence/` directory only when needed. Continue designated legacy reports without moving them.

```text
**Owner:** <responsible developer>

# <Task title>

Date: <execution date>
Request/scope: <summary>
Work: <milestone/task ID and owning-specification link>
Module(s): <affected modules; _shared placement if cross-module/repository-wide>
Baseline: <linked specification/plan revision; starting Git commit>
Execution: PACR; <budget>; <short/full>; <final revision or uncommitted state>
Status: <work/verification status; human acceptance status separately>
Related reports: <predecessor/follow-up links when applicable>
```

Then use the selected form above. Add its [index](../reports/README.md#report-index) row when creating the report and update status when finishing, including commit/PR references when available. Retain prior dated runs and evidence rather than overwriting them.

Define new work using the [task definition template](../../docs/development.md#task-definition-template) in its owning specification; link that definition rather than copy it here. Link approval to the reviewed scope/revision; keep pending human acceptance separate from passing checks. Report PACR review cycles separately from AI code-generation iterations when both counts are given; zero code-generation iterations is valid.
