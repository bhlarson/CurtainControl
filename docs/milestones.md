# CurtainControl milestones and tasks

This index links to existing work definitions. Scope, checks, and status belong in the linked specifications. Use the [development rules and task template](development.md) to define new work and [HUMANS.md](../HUMANS.md#active-milestonetask) for current selections. An entry is not an assignment, approval, or authorization to run hardware.

## Shared foundation

The [initial system definition](curtain-control-requirements.md#initial-system-definition) is a prerequisite, not a numbered milestone. See the [implementation report](../curtain_control_implementation.md#iteration-4---entry-point-and-startup-regression-repair) for the latest results and their limits.

## Product milestones

The [development milestones](curtain-control-requirements.md#development-milestones) define the order and shared checks. No numbered milestone is accepted.

| Milestone | Definition |
| --- | --- |
| Milestone 1 | [ser2net gateway and web diagnostics](curtain-control-requirements.md#milestone-1-serialrs485-interface--web-server--web-client) |
| Milestone 2 | [SdnApi](curtain-control-requirements.md#milestone-2-sdnapi) |
| Milestone 3 | [Controller](curtain-control-requirements.md#milestone-3-controller) |
| Milestone 4 | [SdnSim and web client](curtain-control-requirements.md#milestone-4-sdnsim--web-client) |
| Milestone 5 | [Scheduler and Automation](curtain-control-requirements.md#milestone-5-scheduler--automation--web-client) |
| Milestone 6 | [WeatherSensor](curtain-control-requirements.md#milestone-6-weathersensor) |
| Milestone 7 | [Diagnostics Reporting](curtain-control-requirements.md#milestone-7-diagnostics-reporting) |

Link a task under its parent milestone only when the owning specification identifies that relationship. Preserve existing milestone numbers and example IDs.

### Milestone 1 tasks

| Task | Assignee | Definition |
| --- | --- | --- |
| M1-serial-interface | Brad Larson | [Direct serial transport (superseded; historical evidence)](work/m1-serial-interface.md) |
| M1-retire-direct-serial | Brad Larson | [Retire the local driver and document ser2net setup](work/m1-retire-direct-serial.md) |
| M1-serial-diagnostics | Brad Larson | [Integrate and verify web diagnostics](work/m1-serial-diagnostics.md) |

## Independent tasks

No independent tasks are indexed. Add a link here when an owning specification defines a standalone task.
