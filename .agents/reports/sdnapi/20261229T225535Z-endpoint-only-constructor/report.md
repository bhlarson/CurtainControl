**Owner:** Brad Larson

# Limit SdnApi construction to the gateway endpoint

Date: 2026-12-29 (UTC)
Request/scope: Retain only the gateway IP address and TCP port in the SdnApi constructor. Remove the per-instance source override and clock from SdnApi without changing wire defaults or timing.
Work: Explicit request; [SdnApi interface](../../../../docs/SdnApiSpec.md#interface).
Module(s): SdnApi, live query example and test.
Baseline: Git `785ede6` plus existing uncommitted SDN changes.
Execution: PACR; up to 3 cycles; short; uncommitted.
Status: Non-live suite passed; live test skipped; human acceptance pending.

### Final results

- Outcome: `SdnApi(address, port)` no longer has per-instance `_controller` or `_clock` fields. The encoder retains legacy source `0x000001`; SdnApi uses standard monotonic timestamps and asyncio timing. The read-only tools require explicit confirmation that the fixed source is unused.
- Verification: An offline constructor probe confirmed the exact two arguments, disconnected construction, and legacy source bytes. The example rejected missing source confirmation. Pytest with strict markers and live opt-in unset reported 36 passed and one skipped. Whitespace checks passed. No gateway was contacted.
- Status: One cycle completed (maximum three). Live verification needs an isolated approved rig without the recorded Basement switch address collision.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi implementation](../../../../curtain_control_app/sdn_api.py) | Modified | Use an endpoint-only constructor and preserve protocol timing. |
| [Read-only example](../../../../examples/sdn_read_only.py) and [live test](../../../../tests/test_sdn_queries.py) | Modified | Remove the override and require fixed-source confirmation. |
| [SdnApi spec](../../../../docs/SdnApiSpec.md#interface) | Modified | Document the endpoint and source-address constraint. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created, respectively | Record verification status. |

### Key decisions

- Keep the protocol-required source address as a constant instead of removing the field from outgoing frames. Do not reuse an occupied source on a live bus.