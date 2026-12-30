**Owner:** Brad Larson

# Align SDN motion verification with the revised specification

Date: 2026-12-30 (UTC)
Request: "Implement the updated SdnApiSpec and tests".
Model: Exact identifier unavailable.
Work: [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi); [Sunroom cases](../20261230T032908Z-implement-sunroom-live-cases/report.md).
Modules: SDN hardware tests, diagnostic CLI, and specification.
Baseline: `82bc8d2` plus existing SDN changes and updated specification.
Execution: PACR; 1 cycle completed (maximum 3); short; uncommitted.
Status: Isolated suite and live reads passed; physical motion blocked at preflight; human acceptance pending.

Iteration 1 plan: Default each travel verification leg to five seconds, retain hardware preflight, and reconcile the documented CLI options with its loopback cases. Verify default, override, read-only behavior, and authorized stopped-motor dispatch without hardware. The unverified physical Basement switch address must not be changed in the inventory.

### Final results

- Applied the five-second default separately to the outbound and restore legs. A positive finite override remains available. The CLI now uses the supported `move(..., value=...)` call and reads by default; movement requires explicit opt-in and stopped feedback.
- Passed: direct checks for the five-second default, finite override, and rejection of infinity; `python -m pytest --strict-markers -q` with hardware disabled: 47 passed, 9 skipped. The CLI loopback checks cover read-only default, refusal on blocked feedback, and exact bytes for an approved move. The scoped whitespace check passed.
- Passed: TCP connect and close on `192.168.1.89:2000` without sending SDN data; this is not a motor communication test.
- Not run: live reads and motion. The inventory still identifies the Basement switch at `0x000001`, and readdressing was not verified. No inventory or physical device setting changed. Stop after the focused cycle; remaining hardware acceptance requires verifying that the fixed controller source is unused on the actual bus.

### Live verification follow-up (2026-12-30 UTC)

- Completed one verification cycle (maximum two). The operator confirmed the fixed source `0x000001` was unused on the selected bus, with exclusive access and verified UART settings. No inventory change was needed.
- `python -m pytest --strict-markers -q -s --tb=short tests/test_sdn_queries.py -m 'hardware and not motion' -k sunroom` passed all four read cases on `192.168.1.89:2000`. Both `0x067944` and `0x067D0E` reported 99% and `blocked`.
- Wink and move/restore were not run: both cases require fresh `stopped` status. No motion frames were sent. The documented status mapping agrees with the decoder; no read or software defect was reproduced, and retrying motion against a blocked motor was not appropriate.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [Hardware tests](../../../../tests/test_sdn_queries.py) | Modified | Use a five-second travel verification default. |
| [CLI](../../../../scripts/sdn_api.py) | Modified | Restore the documented flags and correct movement dispatch. |
| [Protocol tests](../../../../tests/test_sdn_protocol.py) | Modified | Exercise the read-only default and motion path over loopback. |
| [SdnApi specification](../../../../docs/SdnApiSpec.md) | Modified | Document deadline and distinguish physical readdressing from inventory changes. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record acceptance results. |
