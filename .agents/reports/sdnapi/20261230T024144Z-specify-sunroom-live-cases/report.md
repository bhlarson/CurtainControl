**Owner:** Brad Larson

# Live integration cases

Date: 2026-12-30 (UTC)
Request: Document eight live status, position, wink, and position-change/restore cases for Sunroom SE1 and SE2; do not implement them yet.
Model: Exact model identifier not available to this session.
Work: Documentation clarification for [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi).
Modules: SdnApi specification only.
Baseline: `82bc8d2`.
Execution: PACR; one documentation cycle; short; uncommitted.
Status: Cases specified; case 8 target confirmation and human acceptance pending.

### Final results

- Added eight planned hardware cases and distinguished read-only checks, wink, and physical position restoration. Wink remains unsupported until its implementation and profile are verified.
- Checked motor addresses against [SE1](../../../../curtains.yaml#L72) and [SE2](../../../../curtains.yaml#L189) and used the existing rig and motion acceptance requirements. Case 8 proposes repeating the sequence on SE2 and records the conflicting SE1 reference for confirmation before implementation.
- No executable tests changed or ran; all new live cases remain not run.
- Follow-up: Replaced motor names in the scenario table with the canonical SDN addresses `0x067944` and `0x067D0E`, retaining the inventory cross-references and case 8's pending confirmation.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#planned-sunroom-live-integration-cases) | Modified | Define the planned Sunroom live scenarios. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record scope and pending decisions. |
