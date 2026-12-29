**Owner:** Brad Larson

# Establish PACR defaults and report storage

Date: 2026-12-26 (UTC)
Request/scope: Make PACR the default code-generation pattern and create the report index and storage path. Documentation only.
Work: Explicit repository-instructions request; no product milestone change. See the [code-generation instructions](../../../../AGENTS.md#code-generation-methods).
Module(s): `_shared` (repository instructions; no runtime modules changed).
Baseline: Git `35886a0`; existing edits in the [agent instructions](../../../../AGENTS.md) and [project defaults](../../../../HUMANS.md#project-defaults) retained. See the [program specification](../../../../curtain_control_spec.md#specification-authority).
Execution: PACR; up to 3 cycles; short; uncommitted.
Status: Documentation checks passed; human acceptance pending.

### Final results

- Outcome: The shared agent instructions explicitly default to PACR and direct agents to the method, relevant specifications, and report template. The report index and first report are in place.
- Verification: The focused PowerShell check verified 59 Markdown links and anchors, default and report-format routing, and report paths. Scoped `git diff --check` passed. No runtime changes or fresh Copilot/Codex sessions were tested.
- Status: One cycle completed (maximum three); stopped after the documentation checks passed. Human acceptance is pending.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [Agent instructions](../../../../AGENTS.md) | Modified | Activate PACR by default for authorized code generation. |
| [PACR method](../../../methods/pacr.md) | Modified | Align selection, budget, and reporting references with project defaults. |
| [PACR report template](../../../templates/pacr-report.md) | Modified | Point format selection to the project defaults. |
| [Report index](../../README.md) | Created | Track persistent reports, verification, and acceptance. |
| [This report](report.md) | Created | Record the setup and its verification. |

### Key decisions

- Keep one shared instruction entry point for both agents and reuse the existing project defaults for overrides and report format.
- Use `_shared` for this repository-wide change. Create an evidence directory only when there are supporting files to retain.