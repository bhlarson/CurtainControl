**Owner:** Brad Larson

# Implement Sunroom SDN integration cases

Date: 2026-12-30 (UTC)
Request: Implement the refined SDN protocol, wink, and additional live integration cases in 2-4 PACR iterations.
Model: Exact identifier unavailable.
Work: [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi); [Sunroom cases](../20261230T024144Z-specify-sunroom-live-cases/report.md).
Modules: SdnApi and its hardware and loopback tests.
Baseline: `82bc8d2` and existing Sunroom documentation edits.
Execution: PACR; 2 cycles completed (budget 2-4); short; uncommitted.
Status: Isolated checks passed; live reads failed at the gateway; live motion not run; human acceptance pending.

Iteration 1 plan: Verify refined encoding and add a single addressed, empty-DATA wink command through the existing serialized transport. Check exact bytes and invalid destinations over loopback. Implement separately gated hardware cases using the confirmed SE2 address throughout case 8. Run the approved read-only cases; motion is not authorized for execution.

### Final results

- Implemented `wink(motor)` over the existing serialized `SomfyMsg` transport. The refined framing already matched the implementation, so the on-wire encoder was not changed. Wink returns a transmission receipt only.
- Added four read-only and four motion cases for `0x067944` and `0x067D0E`, retaining the original smoke test. Case 8 uses `0x067D0E` throughout as confirmed. Restored the hardware marker, default skip, and fixed-source confirmation. The motion cases also require a single approved motor, range, deadline, tolerance, and for wink, an independently observing operator and verified profile.
- Passed: focused `tests/test_sdn_protocol.py` suite excluding the pre-existing CLI cases: 8 passed. Exact wink wire bytes matched the spec for both addresses; loopback rejected zero, broadcast, and controller addresses. A test-double check verified move/restore on each assigned address and no restoration after a blocked report. Selecting `-m motion` without per-motor approval skipped all four before connection setup.
- Failed: live `tests/test_sdn_queries.py -m 'hardware and not motion' -k sunroom` on the operator-approved gateway `192.168.1.89:2000`: all four reads lost the SDN link before a reply; two teardown paths also recorded remote TCP reset (`WinError 10054`). A single SE1 status retry failed with the same link loss. No request timeout increase or address substitution was made; consult the gateway/session and adapter logs before retrying.
- Failed, pre-existing: the broader focused run reproduced both CLI cases rejecting `--confirm-legacy-source-unused` and `--confirm-motion`, as seen before this change. The CLI was not part of this work item.
- Not run: physical wink or move/restore, the separate SE3 smoke test, and independent RS-485 evidence. Stop after two cycles because live acceptance needs a working gateway session and separate motion authorization.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi](../../../../curtain_control_app/sdn_api.py) | Modified | Add addressed ST30 wink. |
| [Hardware tests](../../../../tests/test_sdn_queries.py) | Modified | Add gated Sunroom read, wink, and move/restore cases. |
| [Protocol tests](../../../../tests/test_sdn_protocol.py) | Modified | Verify the wink frame, receipt, and no-write rejections. |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#sunroom-live-integration-cases) | Modified | Document case selection, approval, and verification limits. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record outcomes and pending acceptance. |
