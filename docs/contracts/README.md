# Shared contracts

This index points to authoritative definitions and shows who exchanges data. It does not assign human ownership or attest to conformance. Confirm affected reviewers through [HUMANS.md](../../HUMANS.md#module-assignments).

| Boundary | Producer and consumers | Definition |
| --- | --- | --- |
| Startup, settings, and persistence | Application and configuration loader; API clients and enabled components | [Initial system](../curtain-control-requirements.md#initial-system-definition), [local configuration boundary](../curtain-control-requirements.md#local-configuration-boundary), and [YAML configuration](../curtain-control-requirements.md#yaml-configuration) |
| Browser/API commands and live state | Application and Controller; browser and automation clients | [API contract](../curtain-control-requirements.md#api-contract) and [REST and live state](../curtain-control-requirements.md#rest-and-live-state) |
| Raw byte transport and SDN protocol | SerialInterface or SdnSim; SdnApi and its milestone-specific callers | [Transport specification](../../ModuleSpec/SerialInterfaceSpec.md#module-specification), [Milestone 2](../curtain-control-requirements.md#milestone-2-sdnapi), and [Milestone 4](../curtain-control-requirements.md#milestone-4-sdnsim--web-client) |
| Control intent and feedback | Application and control inputs; Controller and SdnApi | [Inter-module communication](../curtain-control-requirements.md#inter-module-communication-contract) and [command, feedback, and live state](../curtain-control-requirements.md#command-feedback-and-live-state-communication) |
| Scheduler occurrences and weather observations | Scheduler and WeatherSensor; Controller | [Milestone 5](../curtain-control-requirements.md#milestone-5-scheduler--automation--web-client) and [Milestone 6](../curtain-control-requirements.md#milestone-6-weathersensor) |
| Reporting and recording | Active application components; diagnostics sinks and read-only consumers | [Milestone 7](../curtain-control-requirements.md#milestone-7-diagnostics-reporting) |

Resolve shared fields and model shapes in the [data model specifications](../curtain-control-requirements.md#pydantic-data-models) and owning contracts. Use the [shared-interface template](../templates/module_template.md#interface) for a new standalone boundary. Keep interface approval, implemented behavior, and [recorded evidence](../../curtain_control_implementation.md) distinct. See [open issues](../curtain-control-requirements.md#open-issues) before depending on unverified device behavior.
