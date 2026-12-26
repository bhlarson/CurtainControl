# Shared contracts

This index points to authoritative definitions and shows who exchanges data. It does not assign human ownership or attest to conformance. Confirm affected reviewers through [HUMANS.md](../../HUMANS.md#module-assignments).

| Boundary | Producer and consumers | Definition |
| --- | --- | --- |
| Startup, settings, and persistence | Application and configuration loader; API clients and enabled components | [Initial system](../curtain-control-requirements.md#initial-system-definition), [local configuration boundary](../curtain-control-requirements.md#local-configuration-boundary), and [YAML configuration](../curtain-control-requirements.md#yaml-configuration) |
| Browser/API commands and live state | Application and Controller; browser and automation clients | [API contract](../curtain-control-requirements.md#api-contract) and [REST and live state](../curtain-control-requirements.md#rest-and-live-state) |
| Raw byte transport and SDN protocol | TCP backend backed by ser2net, or SdnSim; SdnApi and its milestone-specific callers | [Gateway and byte backend](../Ser2netSpec.md), [Milestone 2](../curtain-control-requirements.md#milestone-2-sdnapi), and [Milestone 4](../curtain-control-requirements.md#milestone-4-sdnsim--web-client) |
| Control intent and feedback | Application and control inputs; Controller and SdnApi | [Inter-module communication](../curtain-control-requirements.md#inter-module-communication-contract) and [command, feedback, and live state](../curtain-control-requirements.md#command-feedback-and-live-state-communication) |
| MQTT device integration (target) | CurtainController and SdnApi through RabbitMQ; other authorized MQTT integrations use their own device contracts | [MQTT device integration target](#mqtt-device-integration-target) |
| Scheduler occurrences and weather observations | Scheduler and WeatherSensor; Controller | [Milestone 5](../curtain-control-requirements.md#milestone-5-scheduler--automation--web-client) and [Milestone 6](../curtain-control-requirements.md#milestone-6-weathersensor) |
| Reporting and recording | Active application components; diagnostics sinks and read-only consumers | [Milestone 7](../curtain-control-requirements.md#milestone-7-diagnostics-reporting) |

Resolve shared fields and model shapes in the [data model specifications](../curtain-control-requirements.md#pydantic-data-models) and owning contracts. Use the [shared-interface template](../templates/module_template.md#interface) for a new standalone boundary. Keep interface approval, implemented behavior, and [recorded evidence](../../curtain_control_implementation.md) distinct. See [open issues](../curtain-control-requirements.md#open-issues) before depending on unverified device behavior.

## MQTT device integration target

This boundary follows the [target architecture](../curtain-control-requirements.md#target-architecture). It is not an approved wire format, implementation, or change to numbered milestone acceptance.

| Exchange | Responsibility |
| --- | --- |
| Device commands and read-only requests | CurtainController publishes policy-approved movement commands and can request reads. Only authorized producers may publish to device request topics. SdnApi validates supported operations and addresses before dispatch. Requests have an ID and expiry; SdnApi rejects expired work and deduplicates redeliveries without a second bus write. Never retain movement commands or blindly replay an indeterminate write. |
| Command results | SdnApi publishes an explicit result correlated with the request ID, distinguishing rejection, transmission, and indeterminate outcomes. Broker acknowledgment is not bus transmission, and transmission is not confirmed motion or completion. |
| Observations and health | SdnApi publishes motor identity, observed position and motion status where supported, observation time, availability, and errors. Poll moving motors more often than stationary motors within the bus budget, and surface observed physical-control changes where supported. Controller owns desired state, group member verification, bounded reconciliation, and manual override policy. |
| Recovery and snapshots | SdnApi refreshes device observations on reconnect and publishes a full snapshot; otherwise publish changes and periodic health. Provide a snapshot request for new clients. Cached or retained observations remain stale until verified; the broker is not a state database. |

Keep MQTT and raw gateway TCP private. Apply separate least-privilege client/topic permissions, TLS for broker connections, and separate secret storage. Browser/mobile access stays at FastAPI; remote access and Alexa or other optional adapters require their own approved scope. MQTT-capable Shelly devices can share the broker without using the SDN bridge or curtain topics.

Before rollout, agree topic names, payload versions, authentication and authorization, QoS, expiry/deduplication across restart, retained-state behavior, and milestone placement. Verify against the selected RabbitMQ version with an isolated broker and fake or simulated byte backend: command/result correlation, non-retained movement, expired and duplicate requests, unavailable broker/bridge, reconnect and fresh snapshots, access rejection, and cleanup. If AMQP interoperability is selected, verify routing across MQTT and AMQP as well. Keep physical rig verification separate.
