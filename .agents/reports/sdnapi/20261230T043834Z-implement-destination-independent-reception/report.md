**Owner:** Brad Larson

# Implement destination-independent SDN reception

Date: 2026-12-30 (UTC)
Request: "Implement, verify with live tests and document the updated SdnApiSpec".
Model: Exact identifier unavailable.
Work: [Milestone 2 SDN receive path](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi); [destination-independent receive specification](../20261230T043027Z-remove-reply-destination-filter/report.md).
Modules: SdnApi encoder/receiver, SDN protocol fixtures, and read-only hardware tests.
Baseline: `025631a`.
Execution: PACR; two cycles completed (maximum three); short; uncommitted.
Status: Isolated and live read-only checks passed; human acceptance pending.

Iteration 1 plan: Correlate reports without using destination, preserve structurally valid unsupported frames, and keep malformed bytes and unrelated reports from resolving queries. Align fixtures and documentation with the existing `0x000002` source. Verify the receive path over loopback and run four approved read-only Sunroom cases. Do not change motion preflight or send movement commands.

### Final results

- Receive processing keeps valid frames regardless of destination or node type. A supported ST30 reply can resolve a query when its command, motor source, and connection generation match; its destination remains in the raw frame. Frame size, checksum, reserved flags and supported motor payload validation still apply. Unsupported node layouts expose raw frames with unset address fields and cannot produce motor feedback.
- Passed: `python -m pytest -q --tb=short tests/test_sdn_protocol.py`: 11 passed. The loopback results show a reply addressed to `0x000001` completes a query sent by `0x000002`, an unrelated motor cannot complete it, an unknown node frame remains observable, and corruption/timeout handling still passes.
- Passed: `python -m pytest --strict-markers -q` with hardware disabled: 47 passed, nine skipped. The documented encoder example matched the production request, and the unknown-node frame round-tripped through its schema. Scoped whitespace check passed.
- Passed: `tests/test_sdn_queries.py -m "hardware and not motion" -k sunroom` with controller `0x000002`, the two-second reply deadline, and operator-confirmed preflight at `192.168.1.89:2000`: four passed. The decoded reply destinations were all `0x000002`; both motors reported 99% and `blocked`. Destination-independent matching is therefore demonstrated by loopback, not by these live replies.
- Not run: wink, travel/restore, SE3 smoke case, and independent electrical capture. The earlier motion preflight is unchanged and no motion frames were sent. Stopped after integration passed for the requested receive change.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi](../../../../curtain_control_app/sdn_api.py) | Modified | Remove destination filtering and preserve structurally valid unknown-node frames. |
| [Protocol fixtures](../../../../tests/test_sdn_protocol.py) | Modified | Check destination-independent matching and align request frames with source `0x000002`. |
| [SdnApi specification](../../../../docs/SdnApiSpec.md) and [detailed requirements](../../../../docs/curtain-control-requirements.md#sdn-protocol) | Modified | Clarify supported decoding and align source-address examples and preflight. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record verification and limits. |
