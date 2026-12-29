# Shared contracts

This index points to authoritative definitions and shows who exchanges data. It does not assign human ownership or attest to conformance. Confirm affected reviewers through [HUMANS.md](../../HUMANS.md#module-assignments).

| Boundary | Producer and consumers | Definition |
| --- | --- | --- |
| Startup, settings, and persistence | Application and configuration loader; API clients and enabled components | [Initial system](../curtain-control-requirements.md#initial-system-definition), [local configuration boundary](../curtain-control-requirements.md#local-configuration-boundary), and [YAML configuration](../curtain-control-requirements.md#yaml-configuration) |
| Browser/API commands and live state | Application and Controller; browser and automation clients | [API contract](../curtain-control-requirements.md#api-contract) and [REST and live state](../curtain-control-requirements.md#rest-and-live-state) |
| Raw byte transport and SDN protocol | TCP backend backed by ser2net, or SdnSim; SdnApi and its milestone-specific callers | [Gateway and byte backend](../Ser2netSpec.md), [Milestone 2](../curtain-control-requirements.md#milestone-2-sdnapi), and [Milestone 4](../curtain-control-requirements.md#milestone-4-sdnsim--web-client) |
| Control intent and feedback | Application and control inputs; Controller and SdnApi | [Inter-module communication](../curtain-control-requirements.md#inter-module-communication-contract) and [command, feedback, and live state](../curtain-control-requirements.md#command-feedback-and-live-state-communication) |
| MQTT curtain integration (target) | FastAPI and authorized automation clients exchange intents and state with CurtainController through RabbitMQ; SdnApi stays private | [MQTT integration target](#mqtt-device-integration-target) |
| Scheduler occurrences and weather observations | Scheduler and WeatherSensor; Controller | [Milestone 5](../curtain-control-requirements.md#milestone-5-scheduler--automation--web-client) and [Milestone 6](../curtain-control-requirements.md#milestone-6-weathersensor) |
| Reporting and recording | Active application components; diagnostics sinks and read-only consumers | [Milestone 7](../curtain-control-requirements.md#milestone-7-diagnostics-reporting) |

Resolve shared fields and model shapes in the [data model specifications](../curtain-control-requirements.md#pydantic-data-models) and owning contracts. Use the [shared-interface template](../templates/module_template.md#interface) for a new standalone boundary. Keep interface approval, implemented behavior, and [recorded evidence](../../curtain_control_implementation.md) distinct. See [open issues](../curtain-control-requirements.md#open-issues) before depending on unverified device behavior.

## MQTT device integration target

This boundary follows the [target architecture](../curtain-control-requirements.md#target-architecture). It is not an approved wire format, implementation, or change to numbered milestone acceptance.

| Exchange | Responsibility |
| --- | --- |
| Curtain intents and reads | FastAPI and authorized automation clients send validated control intents with request identity, idempotency and applicable revision metadata, and expiry. Controller rejects expired requests and deduplicates redelivery before dispatch. Never retain a control intent that can cause movement. Snapshot requests read Controller's cache; they do not trigger device I/O. |
| Decisions and operations | Controller publishes an explicit decision correlated with the request ID and an operation ID when admitted. Persist applicable target, protection, and deduplication state before device effects. Broker acknowledgment is not Controller admission; SdnApi transmission is not verified motion. Never blindly replay an indeterminate write. |
| Observations and health | SdnApi delivers decoded motor feedback and device health to Controller over its private interface. Controller publishes authoritative curtain snapshots and operation updates with observation freshness and availability; it owns group verification, reconciliation, and manual override policy. Clients do not publish raw SDN requests or motor observations. |
| Recovery and snapshots | Broker interruption does not reset Controller's durable state or require its private device loop to stop. On reconnect, obtain a full Controller snapshot before applying subsequent updates. Cached or retained transport copies cannot make observations fresh. On Controller restart, restore durable state but mark observed physical state stale or unknown until fresh device feedback is available. The broker is not a state database. |

Keep MQTT, the SdnApi interface, and raw gateway TCP private. Apply separate least-privilege client/topic permissions, TLS for broker connections, and separate secret storage. Browser/mobile access stays at FastAPI; remote access and Alexa or other optional adapters require their own approved scope. MQTT-capable Shelly devices can share the broker without access to curtain topics.

Before rollout, agree topic names, payload versions, authentication and authorization, QoS, expiry/deduplication across restart, retained-state behavior, and milestone placement. Verify against the selected RabbitMQ version with an isolated broker and fake or simulated byte backend: intent/decision correlation, non-retained intents, expired and duplicate requests, broker outages with device monitoring and state preservation, Controller restart with fresh-feedback recovery, reconnect snapshots, access rejection, and cleanup. If AMQP interoperability is selected, verify routing across MQTT and AMQP as well. Keep physical rig verification separate.
