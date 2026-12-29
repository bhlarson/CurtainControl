# SdnApi service

**Status:** Target private device interface; the [Milestone 2 protocol specification](curtain-control-requirements.md#milestone-2-sdnapi) still governs protocol behavior and existing acceptance.

## Description

SdnApi executes Somfy SDN requests behind CurtainController. It owns protocol validation, framing, reply matching, and shared bus scheduling. It does not consume MQTT intents or own desired state, schedules, or protection policy.

## Interface

- Northbound: accept private, policy-approved device requests and read queries from CurtainController. Return correlated transmission results or typed errors, and deliver decoded motor observations and device health. CurtainController owns the [client-facing MQTT boundary](contracts/README.md#mqtt-device-integration-target).
- Southbound: use exactly one byte backend, either the [raw TCP backend for ser2net](Ser2netSpec.md) or [SdnSim](curtain-control-requirements.md#milestone-4-sdnsim--web-client). MQTT clients never use the byte interface.

## Use

CurtainController calls SdnApi directly to send approved device commands and consume feedback for operation verification. Validate the private device path with isolated fixtures and retain the protocol and hardware checks under the existing milestones.

## Design

Keep the Controller's MQTT adapter separate from SDN framing, transaction scheduling, and byte transport. Run one active SdnApi instance per bus, with one backend receive owner and serialized bus transactions. Simulated execution keeps the same private device interface without connecting to the gateway. Report transport health and decoded feedback separately from command results so a successful write is not mistaken for movement.
