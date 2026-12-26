# SdnApi service

**Status:** Target MQTT integration; the [Milestone 2 protocol specification](curtain-control-requirements.md#milestone-2-sdnapi) still governs protocol behavior and existing acceptance.

## Description

SdnApi bridges RabbitMQ MQTT messages to Somfy SDN commands and observations. It owns protocol validation, framing, reply matching, and shared bus scheduling. It does not own desired state, schedules, or protection policy.

## Interface

- Northbound: consume authorized device requests and publish correlated results, observations, snapshots, and health through the [MQTT device integration contract](contracts/README.md#mqtt-device-integration-target).
- Southbound: use exactly one byte backend, either the [raw TCP backend for ser2net](Ser2netSpec.md) or [SdnSim](curtain-control-requirements.md#milestone-4-sdnsim--web-client). MQTT clients never use the byte interface.

## Use

CurtainController uses MQTT to send approved device commands and consume feedback for operation verification. Validate the broker path with isolated fixtures; retain the protocol and hardware checks under the existing milestones.

## Design

Keep MQTT delivery, SDN framing and transaction scheduling, and byte transport separate. Run one active SdnApi instance per bus, with one backend receive owner and serialized bus transactions. Simulated execution keeps the same MQTT interface without connecting to the gateway. Publish transport health and decoded feedback separately from command results so neither delivery nor a successful write is mistaken for movement.
