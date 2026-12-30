**Owner:** Brad Larson

# Specify a single outbound SDN encoder

Date: 2026-12-30 (UTC)
Request: Require `somfy_msg()` to prepare the device message for every SDN command.
Model: Exact identifier unavailable.
Work: Documentation clarification for [Milestone 2 SDN framing](../../../../docs/curtain-control-requirements.md#sdn-protocol).
Modules: SdnApi specification only.
Baseline: `a551776` plus existing worktree edits.
Execution: PACR; one documentation cycle; short; uncommitted.
Status: Specification updated; runtime naming alignment and human acceptance pending.

### Final results

- Required one outbound encoder, with logical DATA supplied by command helpers and immutable encoded bytes sent unchanged by the transport. Compatibility entry points must delegate to the same algorithm.
- Reviewed the requirement against the existing encoder and framing rules. No runtime code changed, no tests ran, and no hardware was contacted. Future implementation verification should cover the canonical entry point and representative query and control dispatch.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#somfymsg-format) | Modified | Require the canonical encoder on all outbound command paths. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record scope and implementation follow-up. |
