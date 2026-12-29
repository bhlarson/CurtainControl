# Agent working instructions

Implement the approved task in the attached work record using the [PACR](.agents\methods\pacr.md) development process.  Plan iteration 1 of the task as follows:
1. State the prompt and model in the report
2. Describe in the report task the agent will perform
3. Identify in the report the specification the milestone and task that is being implemented
4. Identify in the report the modules that will be impacted
5. Identify in the report how the tasks will be verified
6. Implement the features in compliance with the specification and previous implementation decisions
7. Identify the impact of this change including areas needing specific testing.

Use fixtures and legacy code only for their labeled purpose. Run
live tests with internet, network and device communications as part of unit and integration tests.  Report which acceptance checks passed, failed, or were not run.

## Before starting
1. Use this list to find the specification sources relevant to the task:
    - [Program specification](curtain_control_spec.md): product scope, system-wide requirements, and acceptance criteria that span modules.
    - [Detailed requirements](docs/curtain-control-requirements.md): initial-system and milestone behavior, target architecture, SDN protocol reference, requirement IDs, and verification criteria.
    - [Module and specification index](curtain_control_spec.md#module-and-specification-index): find the owning specification for a module, or its milestone contract if it has no standalone spec.
    - [Shared contracts](docs/contracts/README.md): find the authoritative interface and identify its producers and consumers when a task crosses module boundaries.
    - [ser2net gateway specification](docs/Ser2netSpec.md): TCP byte transport, gateway and RS-485 adapter responsibilities, configuration, and isolated versus real-rig verification.
    - [SdnApi service specification](docs/SdnApiSpec.md): private Controller-to-SDN device interface and byte-backend boundaries. Use the [Milestone 2 protocol specification](docs/curtain-control-requirements.md#milestone-2-sdnapi) for protocol behavior and acceptance.
2. Select and incorporate the relevant program specification based on the task being performed.
3. Resolve the supported developer and work item through [HUMANS.md](HUMANS.md). Confirm the request, permitted scope, acceptance checks, and any required approvals using the [development rules](docs/development.md). Do not infer authorization from the roadmap or an active-work pointer.
4. Check the worktree and relevant implementation, tests, and prior evidence. Keep unrelated edits intact. Treat historical reports, legacy JavaScript, and retained Python modules as context, not proof of current acceptance.

## Code-generation methods

Use [PACR (Plan, Act, Critique, Revise)](.agents/methods/pacr.md) by default for authorized code generation. Before planning, read and follow the method, the [program specification](curtain_control_spec.md), and the detailed requirements, module specifications, and shared contracts that govern the task. Resolve compatible task-specific overrides through the [project defaults and selection rules](HUMANS.md#project-defaults).

Work on one authorized item per cycle. Specify expected behavior and focused checks before acting. Follow the PACR iteration budget and stop rules. Report unresolved conflicts rather than rewriting requirements to fit existing code. A cycle, commit, or passing check is not human acceptance.

### PACR report format

Read the [PACR report template](.agents/templates/pacr-report.md) and use the [format defaults in HUMANS.md](HUMANS.md#project-defaults). Follow the [persistence rules](.agents/methods/pacr.md#destination-and-persistence) for each qualifying task. Create or resume its report under `.agents/reports/<module>/<UTC-timestamp>-<task-slug>/report.md` and keep the [report index](.agents/reports/README.md#report-index) current. Use `_shared` for repository-wide or cross-module work. Create an adjacent `evidence/` directory only when there is evidence to retain.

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
