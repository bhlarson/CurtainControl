# Collaboration directory and project defaults

**Project specification owner:** Brad Larson

This register records project defaults, human assignments, and active-work pointers. It does not define product behavior or grant authority to run hardware, commit, push, merge, or approve work. See the [program specification](curtain_control_spec.md) and [agent working instructions](AGENTS.md).

## Project defaults

Use [PACR (Plan, Act, Critique, Revise)](.agents/methods/pacr.md) as the default code-generation method, including for authorized implementation under the [milestone program generation process](docs/curtain-control-requirements.md#program-generation-process). An explicit task instruction may select a different method only if it is compatible with the work item's requirements. No per-developer method or iteration-budget overrides are recorded.

Document code-generation work using the [PACR report template](.agents/templates/pacr-report.md). Use the short form by default and the full form when `-full_report` is requested. Follow the [PACR reporting rules](.agents/methods/pacr.md#reporting) for when to persist a report and where to put it.

### Resolving the active user and defaults

1. Run `git var GIT_AUTHOR_IDENT` in this worktree. Use only the author name as a lookup hint; do not record the email or timestamp. This is not authentication or proof of authorization.
2. Use the explicit request and work record to confirm the developer being supported. Ask when identity, assignment, or continuation is ambiguous. Do not edit Git settings to force a match.
3. Apply explicit compatible task instructions before project defaults. Record the selected work item, developer, method, and any approved iteration budget in the work context.

## Active milestone/task

| Developer | Active milestone | Selected task |
| --- | --- | --- |
| Brad Larson | [Milestone 1: ser2net gateway and web diagnostics](docs/milestones.md#milestone-1-tasks) | No task selected; the [direct serial transport task](docs/work/m1-serial-interface.md) was superseded. |

Select explicitly requested work before consulting a standing pointer. A pointer links to the owning definition; it does not authorize execution or imply acceptance. When recording concurrent work, qualify pointers by developer and branch/worktree as needed. Clear pointers after explicit acceptance, cancellation, or redirection; do not mark work accepted on a developer's behalf.

## Module assignments

Module boundaries and public contracts are listed in the [program specification](curtain_control_spec.md#module-and-specification-index) and [shared-contract register](docs/contracts/README.md). No separate standing human assignments are recorded for the application, gateway backend, SdnApi, CurtainController, SdnSim, scheduler, WeatherSensor, or diagnostics. Confirm the responsible developer for each authorized task; specification ownership alone does not assign implementation or review.

## Developer and agent responsibilities

- A human may delegate scoped work to an agent without transferring ownership or approval authority. Record new standing assignments only when explicitly authorized.
- For shared entry points, configuration, dependencies, or integration changes, identify affected module and contract reviewers before acting. Follow the [cross-boundary review rules](AGENTS.md#cross-boundary-changes).
- Record scope, status, and review evidence in the owning [work definition](docs/development.md#minimum-definition-and-location), not in a duplicate backlog here.
