**Owner:** Brad Larson

# Integrate the canonical SdnApi encoder

Date: 2026-12-30 (UTC)
Request: Integrate the specified encoder into the `SdnApi` class.
Model: Exact identifier unavailable.
Work: [Milestone 2 SDN framing](../../../../docs/curtain-control-requirements.md#sdn-protocol); [encoder requirement](../20261230T185236Z-specify-canonical-somfy-encoder/report.md).
Modules: SdnApi and protocol tests.
Baseline: `a551776` with existing worktree changes.
Execution: PACR; one focused cycle; short; uncommitted.
Status: Focused offline verification passed; human acceptance pending.

Iteration 1 plan: Move the existing validated encoder into `SdnApi.somfy_msg()`, route query, movement and direct dispatch through that method, and preserve the existing signatures of both compatibility entry points. Verify exact frames over loopback; no live hardware execution is needed for this encoder relocation.

### Final results

- All outbound frame construction now uses the validated `SdnApi.somfy_msg()` static method. Module `sdn_msg()` and `SdnApi.SdnMsg()` retain their previous keyword names and default DATA behavior through a single compatibility wrapper.
- Passed: `pytest --strict-markers -q --tb=short tests/test_sdn_protocol.py -k 'query_address_encoding or st30_move_payloads or position_and_status_over_loopback or wink or move_and_stop'` (15 passed, 7 deselected). A separate offline native-group stop check matched the expected frame. No live hardware was contacted.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi](../../../../curtain_control_app/sdn_api.py) | Modified | Define and use one class-level encoder. |
| [Protocol tests](../../../../tests/test_sdn_protocol.py) | Modified | Check the new and compatibility entry points against the same fixture. |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#somfymsg-format) | Modified | Describe the implemented encoder and compatibility behavior. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record verification. |
