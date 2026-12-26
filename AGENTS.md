# Agent working instructions

## Before starting
1. The overall program specification is defined in the following files:
    - [program specification](curtain_control_spec.md): top-level index and document links to specific spec documents
    - [detailed requirements](docs/curtain-control-requirements.md): program architecture, module definitions, detailed project milestones, SDN protocal reference
    - [module specifications](curtain_control_spec.md#module-and-specification-index), 
    - [shared contracts](docs/contracts/README.md).
2. Select and incorprate the relevant program specification based on the task being performed.
3. Resolve the supported developer and work item through [HUMANS.md](HUMANS.md). Confirm the request, permitted scope, acceptance checks, and any required approvals using the [development rules](docs/development.md). Do not infer authorization from the roadmap or an active-work pointer.
4. Check the worktree and relevant implementation, tests, and prior evidence. Keep unrelated edits intact. Treat historical reports, legacy JavaScript, and retained Python modules as context, not proof of current acceptance.

## Code-generation methods

Use the [project defaults and selection rules](HUMANS.md#project-defaults). Work on one authorized item per cycle. Specify expected behavior and checks before acting; report unresolved conflicts rather than rewriting requirements to fit existing code.

| Method | Procedure |
| --- | --- |
| PACR (Plan, Act, Critique, Revise) | Plan the smallest scoped change and checks. Act within scope using existing components and focused tests. Critique observable behavior, errors, cleanup, and earlier contract regressions against the specification. Revise failures and rerun affected checks. |
| SPIV (Specify, Plan, Implement, Validate) | Confirm the requirement and acceptance checks, plan the change, implement only what was authorized, and validate. Fix defects without changing acceptance criteria. Use only when compatible with the selected work's method requirements. |

Honor an explicitly approved PACR iteration budget; otherwise continue only while material findings require another cycle. Stop for blockers, required approval, or cancellation. Report concise final results by default; include per-cycle detail when requested. Record the work item, baseline, changed artifacts, checks and actual results, limitations, and any pending approval. A cycle, commit, or passing check is not human acceptance.

## Choosing the change path

| Change | Required review |
| --- | --- |
| Local change preserving public interfaces and behavior relied on by other modules | The assigned developer reviews scoped changes and focused checks. Commit only when separately authorized. |
| Shared contract, another module's observable behavior, or repository-wide rules affecting multiple assignments | Use a branch and pull request targeting the default branch when publishing is authorized. Get approval from all affected developers before merge. |
| Ownership, scope, or boundary impact unclear | Confirm with the supported developer before proceeding with the affected work. |

### Cross-boundary changes

Agree changes to semantics, defaults, units, errors, schemas, and side effects before implementing either side independently. Update canonical contracts, affected producers and consumers, and relevant fixtures together, or document an agreed migration. Verify both sides and representative integration. An agent review does not replace affected human approval, and material changes require renewed review. Do not commit, push, merge, or deploy without authorization.

## CurtainControl acceptance boundaries

- Preserve milestone isolation. Initialize only enabled components; retained source is not proof of a working feature.
- Use isolated fixtures for routine tests. Do not open a physical serial port, move a curtain, or call a live provider on the strength of a roadmap entry or documentation request. Follow the [backend and rig checks](docs/curtain-control-requirements.md#mocked-simulated-and-real-communication-backends) for separately authorized acceptance.
- Distinguish mock, simulator, and production-driver evidence. Missing rig, unsupported hardware, and deferred checks are not a pass. Preserve existing example and test IDs.
- Keep secrets out of source, logs, responses, captures, and task evidence. Follow the [credentials guide](docs/secrets.md).

## Documentation rules

Follow the [repository file structure](docs/file_structure.md) and use the [documentation index](docs/README.md) to find the authoritative home. Keep module behavior and shared contracts separate from work records. Update links with moves. Preserve requirement IDs and historical approvals, and label proposals, deferred work, and unverified results explicitly.
