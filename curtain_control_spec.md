# CurtainControl program specification

**Owner:** Brad Larson

## Purpose and scope

Replace the legacy Node.js server in stages with a Python FastAPI service for Somfy SDN curtains. Preserve compatible device commands and serial settings. The completed service supports real RS-485 and simulated operation, manual and scheduled control, and diagnostics. The bundled browser client uses plain HTML, CSS, and JavaScript; it does not carry over the legacy UI or Socket.IO.

The initial system is implemented. The seven numbered milestones are not yet accepted.

## Specification authority

This document defines product scope, system-wide requirements, and cross-module acceptance. The [detailed requirements](docs/curtain-control-requirements.md) define milestone behavior, stable requirement IDs, and acceptance cases. Use the module specifications for public behavior, usage, and design, the [shared-contract register](docs/contracts/README.md) to find producer and consumer obligations, and the [data models](docs/curtain-control-requirements.md#pydantic-data-models) for shared data definitions.

Give each requirement one authoritative home and link to it elsewhere. Use the [development rules and task template](docs/development.md#task-definition-template) to define and review work. Follow the [file structure](docs/file_structure.md) and [agent instructions](AGENTS.md). See [HUMANS.md](HUMANS.md) for assignments and defaults and the [documentation index](docs/README.md) for other references.

The [creator interview](docs/curtain-control-requirements.md#creator-interview), legacy JavaScript, and [implementation report](curtain_control_implementation.md) provide background or evidence, not new requirements. Resolve conflicts before implementing affected behavior.

<a id="system-workflow"></a>

## Terminology and workflow

| Term | Meaning |
| --- | --- |
| Control intent | A request for Controller to evaluate under its policy; admission does not establish physical completion. |
| Target state | The desired curtain position; distinct from what the device reports. |
| Observed state | State derived from decoded device feedback, with freshness and health tracked separately from the target. |
| Mock backend | An isolated test double for deterministic byte and fault cases. |
| Simulator | The stateful SdnSim backend, which exercises the normal protocol and control path without a serial port. |
| Production hardware path | The TCP byte backend, `ser2net` gateway, and configured RS-485 adapter and rig. Its evidence cannot come from a mock or simulator. |

1. Start the web service with local YAML settings. Validate and initialize only the enabled components before serving requests.
2. Accept browser or API commands. Scheduler occurrences and weather observations enter through their own interfaces. CurtainController decides what action, if any, to take.
3. Send accepted commands through SdnApi and exactly one byte backend. Real mode uses a raw TCP connection to `ser2net`, which owns the RS-485 adapter. From Milestone 4, SdnSim simulates Somfy SDN curtains without opening a serial port or contacting a gateway.
4. Publish actual state from observed feedback, separately from the target. Serve cached snapshots over HTTP and live updates over WebSocket with HTTP polling fallback.
5. Retain earlier diagnostic views and add reporting as the milestones progress. Diagnostics do not bypass control policy.

See the [use cases](docs/curtain-control-requirements.md#use-cases) for the complete scenario list.

## System-wide requirements

- Use one local `config.yaml` for persistent configuration, with startup loading and validated API changes. Do not depend on an external SQL database. Follow the [credentials guide](docs/secrets.md): keep provider secrets separate from settings and out of logs, browser assets, and responses.
- Log startup failures and exit without serving. Use ordinary component lifecycle methods for cleanup.
- Keep control policy, target state, and observed state in CurtainController. Scheduler computes occurrences; WeatherSensor reports observations and health. Neither commands motors.
- Verify movement with fresh feedback. Do not report desired state as actual state. Keep retries and reconciliation bounded, and respect stop, faults, and stale data.
- Build only what the current milestone needs. Keep Alexa, browser authentication, and simulator fidelity and learning out of the active scope. See the [complete requirements and verification mapping](docs/curtain-control-requirements.md#functional-requirements).
- Keep Raspberry Pi `ser2net` installation, configuration, and listener checks in the [README setup guide](README.md#set-up-ser2net-on-raspberry-pi). Gateway deployment and physical bus acceptance are separate checks.

## Module and specification index

Use the [module template](docs/templates/module_template.md) for Description, Interface, Use, and Design in new standalone specifications. Existing milestone contracts remain in force where no standalone specification is defined.

| Module or boundary | Purpose | Specification |
| --- | --- | --- |
| CurtainControl application and browser client | Load settings, host the API and client, and present control and diagnostic results. | [Initial system](docs/curtain-control-requirements.md#initial-system-definition), [application integration](docs/curtain-control-requirements.md#application-integration) |
| ser2net gateway and TCP byte backend | Bridge raw bytes to one RS-485 adapter; keep OS serial ownership outside CurtainControl. | [Gateway specification](ModuleSpec/Ser2netSpec.md) |
| SdnApi | Encode commands, parse replies, and coordinate SDN communication. | [Milestone 2 protocol contract](docs/curtain-control-requirements.md#milestone-2-sdnapi) |
| CurtainController | Own control policy, targets, observed state, and operation verification. | [Milestone 3 control contract](docs/curtain-control-requirements.md#milestone-3-controller) |
| SdnSim | Simulate the bus and motor behavior at the byte boundary. | [Milestone 4 simulator contract](docs/curtain-control-requirements.md#milestone-4-sdnsim--web-client) |
| Scheduler and Automation | Calculate timed and celestial occurrences and deliver them to Controller. | [Milestone 5 scheduling contract](docs/curtain-control-requirements.md#milestone-5-scheduler--automation--web-client) |
| WeatherSensor | Fetch and publish normalized observations and provider health. | [Milestone 6 observations contract](docs/curtain-control-requirements.md#milestone-6-weathersensor) |
| Diagnostics Reporting | Correlate operational evidence and support optional raw recordings. | [Milestone 7 reporting contract](docs/curtain-control-requirements.md#milestone-7-diagnostics-reporting) |

### Initial implementation design

The current FastAPI foundation serves plain browser assets, reads local YAML, exposes the initial configuration API, and writes UTC logs. The launcher stays at the repository root; Python support modules live in `curtain_control_app/`. It starts no serial transport, Controller, simulator, scheduler, weather provider, or diagnostic reporting. See the [initial system guide](docs/initial-system.md) for what runs today, including local CLI defaults that differ from the specified production paths. Later milestones extend this application rather than activating retained modules ahead of their milestone.

## Product milestones

The shared foundation precedes these seven milestones. Keep their existing numbering and order:

1. [ser2net gateway and web diagnostics](docs/curtain-control-requirements.md#milestone-1-serialrs485-interface--web-server--web-client): add the TCP byte backend and gateway diagnostic views.
2. [SdnApi](docs/curtain-control-requirements.md#milestone-2-sdnapi): add protocol handling, device inventory, and read-only device verification.
3. [CurtainController](docs/curtain-control-requirements.md#milestone-3-controller): add verified motor/group control, protection, and bounded reconciliation.
4. [SdnSim](docs/curtain-control-requirements.md#milestone-4-sdnsim--web-client): exercise the same control workflow with a stateful simulated backend.
5. [Scheduler and Automation](docs/curtain-control-requirements.md#milestone-5-scheduler--automation--web-client): add rule configuration and timed or celestial occurrences.
6. [WeatherSensor](docs/curtain-control-requirements.md#milestone-6-weathersensor): add provider observations and Controller-owned weather decisions.
7. [Diagnostics Reporting](docs/curtain-control-requirements.md#milestone-7-diagnostics-reporting): correlate health, decisions, operations, and optional raw recordings.

Define each new milestone or task once in its owning specification or linked work record. Leave scope, checks, and status there. In the [milestones and tasks index](docs/milestones.md), link subtasks under their parent and standalone work under Independent tasks. Use [HUMANS.md](HUMANS.md#active-milestonetask) for current selections and the [milestone implementation process](docs/curtain-control-requirements.md#program-generation-process) for authorized milestone work. Neither a roadmap entry nor a selection authorizes implementation, hardware access, or acceptance.

## Cross-module acceptance criteria

- Verify the shared foundation and both producer and consumer sides of changed interfaces, including a representative integration flow, observable errors, and cleanup. Check shared data formats and examples against the owning contracts. Preserve the stable IDs in the [acceptance criteria](docs/curtain-control-requirements.md#tests).
- Deliver executable mock and real-hardware tests alongside the hardware-facing behavior in Milestones 1–3. Routine runs use isolated fixtures and never open a port. When an authorized rig is available, run the [hardware suite](docs/curtain-control-requirements.md#mocked-simulated-and-real-communication-backends) explicitly through the production driver. Run read-only checks separately from movement checks. Keep mock, simulator, and real-driver evidence separate: missing hardware is not a pass, and Milestone 4 simulation is not a substitute.
- Verify that the browser and API present the same truthful state and preserve earlier diagnostics without opening a competing port or bypassing policy.
- Record what passed, failed, was unsupported, was not run, or remains deferred. Identify historical results and checks that still need a deployed system or rig.

## Requirement references and open decisions

Use these references to find the governing definitions. The [functional requirements and verification mapping](docs/curtain-control-requirements.md#functional-requirements) retains the complete list and existing IDs.

| Requirement IDs | Where to find the details |
| --- | --- |
| FR-001, FR-004, FR-041 | [Initial system definition](docs/curtain-control-requirements.md#initial-system-definition) and [local configuration boundary](docs/curtain-control-requirements.md#local-configuration-boundary) |
| FR-011 | [Credentials and deployment requirements](docs/curtain-control-requirements.md#program-environment) |
| FR-014, FR-016, FR-022, FR-026 | [Command, feedback, and live-state communication](docs/curtain-control-requirements.md#command-feedback-and-live-state-communication), [REST and live state](docs/curtain-control-requirements.md#rest-and-live-state), and [Controller](docs/curtain-control-requirements.md#milestone-3-controller) |
| FR-018, FR-040 | [Backend and rig checks](docs/curtain-control-requirements.md#mocked-simulated-and-real-communication-backends) and [read-only device verification](docs/curtain-control-requirements.md#milestone-2-sdnapi) |
| FR-021, FR-038 | [Deferred simulator fidelity and learning](docs/curtain-control-requirements.md#simulation-fidelity-and-learning-deferred) |

- **Unresolved device details:** Verify position/status response layouts, device position conventions, group addressing, and polling timing before relying on them for hardware acceptance.
- **Pending deployment and evidence:** Supply the gateway endpoint, adapter path, and gateway configuration. Applicable SI06 and H01–H06 checks must be verified through `ser2net`; historical local-driver evidence does not count.
- **Deferred work:** Browser authentication, Alexa, and simulator fidelity and learning are outside active acceptance. Unsupported SDN commands require separate specifications and verification before they are enabled.

See the [open issues](docs/curtain-control-requirements.md#open-issues) and [deferred extensions](docs/curtain-control-requirements.md#deferred-extensions) for details.
