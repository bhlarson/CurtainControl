**Owner:** Brad Larson

# Specify SdnApi CTRL_WINK

Date: 2026-12-30 (UTC)
Request: Include section 4.4.3.5 `CTRL_WINK` (`0x05`) in the SdnApi specification.
Model: Exact model identifier not available to this session.
Work: Documentation clarification for [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi).
Modules: SdnApi specification only.
Baseline: `d41c759` plus existing worktree edits.
Execution: PACR; one documentation cycle; short; uncommitted.
Status: Documentation reviewed; human acceptance pending.

### Final results

- Outcome: Documented the addressed motor, empty DATA, optional acknowledgment semantics, and deferred motion verification. No executable behavior changed.
- Verification: Reviewed the opcode and protocol behavior against the [Milestone 2 command table](../../../../docs/curtain-control-requirements.md#sdn-protocol). No tests or device operations were run for this documentation-only change.
- Impact: Enabling the method requires a verified profile, a wire fixture, and an authorized movement check.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#physical-identification-ctrl_wink-0x05) | Modified | Document physical identification with `CTRL_WINK`. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record scope and verification. |
