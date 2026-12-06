# Development work: tasks and milestones

These rules organize work without changing the [program specification](../curtain_control_spec.md), milestone order, or prior results. [AGENTS.md](../AGENTS.md) defines methods and change review. [HUMANS.md](../HUMANS.md) records defaults, assignments, and active pointers.

## Definitions and assignment

- A **task** is a bounded change or investigation. It can be standalone or part of one milestone. Before execution it has exactly one human assignee; an unassigned task remains planned.
- A **milestone** is a reviewable outcome with zero or more tasks. Multiple humans may share a milestone, but that does not assign individual tasks. A directly executed milestone with no tasks needs one responsible human.
- A **work item** is the single assigned task or directly scoped milestone being executed. Selecting a milestone does not authorize all child tasks. An **iteration** is one execution cycle on one work item and need not generate code.

Task assignment is separate from module ownership and reviewer authority. A matching explicit request can authorize the requested work for the supported developer. Agents cannot assign themselves, transfer assignments, or expand a design-only or documentation-only request into implementation.

## Minimum definition and location

Define work once in the owning specification or a linked work record, following the [file structure](file_structure.md). Link it from the [milestones and tasks index](milestones.md). Issues, pull requests, and reports point to the definition and store evidence; they do not create competing requirements. Preserve existing milestone definitions and IDs.

### Task definition template

```markdown
### <stable task ID> - <title>

- Assignee: <one human, or Unassigned while planned>
- Parent milestone: <link, if applicable>
- Scope: <permitted work, affected boundaries, and exclusions>
- Done when: <observable acceptance and relevant regression checks>
- State: planned
- References: <requirements/contracts; add baseline, authorization, checks, and review as work progresses>
```

For milestones, list assigned humans and task links instead of an individual task assignee. Record their own acceptance criteria. Use document checks for documentation work, and identify mock, simulation, or approved hardware evidence where applicable.

## Lifecycle and review

| State or action | Requirement |
| --- | --- |
| Planned | Define scope and checks. Roadmap inclusion is not authorization. |
| Active | Confirm assignee, permitted scope, dependencies, Git baseline, and applicable approvals before acting. Record the active item when needed. |
| Review | Run focused checks, link actual results and changed artifacts, and record limitations and blockers. Follow the [change path](../AGENTS.md#choosing-the-change-path). |
| Accepted | Record explicit human approval for the reviewed revision and scope, then clear the active pointer. Acceptance of a milestone also requires disposition of its required tasks and its own checks. |
| Cancelled or resumed | Confirm with the responsible human, record the reason or changed scope, and preserve referenced evidence. Resumed work keeps its ID. |

One iteration and one commit cover at most one work item; a task may span multiple commits. Do not stage unrelated edits. Review records must identify the work ID, baseline, relevant contracts, actual results, and the accepted revision when approved. Passing checks and historical reports are evidence, not permission or acceptance.
