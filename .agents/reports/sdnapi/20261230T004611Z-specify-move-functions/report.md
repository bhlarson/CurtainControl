**Owner:** Brad Larson

# Specify SdnApi absolute and relative moves

Date: 2026-12-30 (UTC)
Request: Update the SdnApi specification to cover all base `CTRL_MOVETO` functions (down/up limits, IP, pulses, percent) and all `CTRL_MOVEOF` functions.
Model: Exact model identifier not available to this session.
Work: Documentation clarification for [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi).
Modules: SdnApi specification only; no executable changes.
Baseline: `d41c759` plus existing worktree changes, including the [live read-only verification](../20261230T001743Z-verify-sdnapi-queries/report.md).
Execution: PACR; one documentation cycle; short; uncommitted.
Status: Documentation updated; human acceptance pending.

### Final results

- Outcome: Mapped the five absolute functions and six relative functions to typed API methods, logical payload layout, directions, and units. Distinguished relative timed moves from `CTRL_MOVE` and preserved the existing capability gates.
- Verification: Reviewed the function codes and relative time units against the [Milestone 2 command table](../../../../docs/curtain-control-requirements.md#sdn-protocol) and the base request payload against [existing JavaScript helpers](../../../../sdn-protocol.js#L71). No code tests or device operations were run for this documentation-only update.
- Impact: Future implementations need profile-specific wire fixtures and authorized hardware acceptance for IP, absolute pulse, and relative moves. No commands were enabled.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#absolute-and-relative-moves) | Modified | Specify absolute and relative move functions and payloads. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record scope and verification. |
