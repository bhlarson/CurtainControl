**Owner:** Brad Larson

# Specify destination-independent SDN reception

Date: 2026-12-30 (UTC)
Request: Remove reply filtering in the spec and process all SDN network traffic.
Model: Exact identifier unavailable.
Work: Documentation follow-up for [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi).
Modules: SdnApi specification only.
Baseline: `82bc8d2` plus existing worktree changes.
Execution: PACR; one documentation cycle; short; uncommitted.
Status: Specification updated; runtime alignment and human acceptance pending.

### Final results

- Destination address is retained as metadata, not used to reject a received report or match a query. Structural validation, passive decoding, and query correlation by command, source motor, selector, and generation remain required.
- Reviewed the [specification](../../../../docs/SdnApiSpec.md#read-queries) for consistency between query matching and passive reception. No implementation or tests changed; no hardware was contacted.
- Follow-up implementation must verify that a valid reply addressed elsewhere can satisfy the expected query, while unrelated or malformed traffic cannot.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi specification](../../../../docs/SdnApiSpec.md) | Modified | Specify destination-independent receive and correlation behavior. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record scope and remaining verification. |
