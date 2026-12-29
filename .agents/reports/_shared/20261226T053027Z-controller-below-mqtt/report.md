**Owner:** Brad Larson

# Place CurtainController below MQTT

Date: 2026-12-26 (UTC)
Request/scope: Move CurtainController to the device side of MQTT in the target specification and diagrams. Documentation only.
Work: Explicit target-design request; see [Target Architecture](../../../../docs/curtain-control-requirements.md#target-architecture).
Module(s): `_shared` (FastAPI, MQTT, CurtainController, SdnApi, and ser2net documentation).
Baseline: Git `35886a0`; pre-existing agent workflow and report edits retained. Numbered milestone acceptance is unchanged.
Execution: PACR; up to 3 cycles; short; uncommitted.
Status: Documentation checks passed; affected-owner review and human acceptance pending.

### Final results

- Outcome: MQTT now carries client intents and Controller decisions and snapshots. CurtainController calls SdnApi privately and remains the authority for control state and feedback verification.
- Verification: A focused PowerShell check verified the topology and sequence of the three changed Mermaid diagrams, state recovery clauses, and the absence of an MQTT-to-SdnApi bypass. The numbered milestone definitions and all other Mermaid diagrams matched Git `35886a0`; scoped `git diff --check` passed. No Mermaid render, broker, simulator, or hardware tests were run.
- Status: One cycle completed (maximum three). The target design is documented, not implemented or accepted. Affected-owner review and approved rollout remain pending.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [Program specification](../../../../curtain_control_spec.md) | Modified | Clarify module responsibilities in the target. |
| [Detailed requirements](../../../../docs/curtain-control-requirements.md) | Modified | Update target architecture, module flow, and command/feedback sequence. |
| [Shared contracts](../../../../docs/contracts/README.md) | Modified | Specify the client MQTT boundary and recovery behavior. |
| [SdnApi specification](../../../../docs/SdnApiSpec.md) and [ser2net specification](../../../../docs/Ser2netSpec.md) | Modified | Align both device-side boundaries with the new topology. |
| [Agent instructions](../../../../AGENTS.md) | Modified | Describe the revised SdnApi specification accurately. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created, respectively | Record documentation verification and pending review. |

### Key decisions

- Terminate MQTT curtain access at Controller so no external client can bypass its policy. Use the private SdnApi boundary for device commands and feedback.
- Preserve durable control state independently of MQTT and require fresh device observations after a Controller restart. Do not treat broker delivery, retained data, or transmission as proof of physical state.