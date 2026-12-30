**Owner:** Brad Larson

# Verify the SdnApi position/status path

Date: 2026-12-30 (UTC)
Request: "Implement and verify the SdnAPISpec in 2-4 PACR iterations. Verify live communications are successfull. The ser2net server is running and workign successfuly from powershell. If it is not working in tests, verify address is correctly translated as showin the js implementation and the timeouts are sufficient."
Model: Exact model identifier not available to this session.
Work: [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi), position/status query conformance (S04/S05/S07/S08 and EX02/H02 where permitted).
Modules: SdnApi and its direct query tests over the existing TCP byte backend.
Baseline: `d41c759` and the working-tree [SdnApi specification](../../../../docs/SdnApiSpec.md); preserve unrelated changes.
Execution: PACR; 3 cycles completed (budget 2-4); short; uncommitted.
Status: Read-only gateway test passed; full milestone and human acceptance pending.

Iteration 1 plan: Verify the request bytes against JavaScript, restore test collection, and make a wrong-destination or stale reply unable to complete a query. Validate matching and publication with independent response bytes over local TCP. Keep commissioning, undocumented profiles, and live motion disabled. Production rig verification requires exclusive, approved read-only access, verified UART settings, and an unused fixed source address.

### Final results

- Outcome: The production SdnApi connected to the approved ser2net rig and decoded position and status for `0x06796E`. The JavaScript-compatible requests were unchanged. The ST30 reply decoder now interprets the swapped wire address fields and verifies node type, command, destination, motor, and connection generation before completing a waiter.
- Initial failures: `pytest` could not collect the SDN hardware test because it imported unused `httpx2`. After collection was fixed, the initial live test connected but timed out on position at 2 seconds. A separate read-only diagnostic with a 5-second deadline captured both position and status replies, but neither matched; the cause was receive-address decoding, not an insufficient timeout. The live test without source confirmation also failed preflight as expected, before any connection.
- Passed: `python -m pytest --strict-markers -q` with live opt-in off: 41 passed, 1 skipped. The isolated cases exercised the published JavaScript-compatible fixture, TCP request bytes, rejection of a reply addressed to a different controller, fragmentation, checksum recovery, timeout and late-reply behavior, and EOF cleanup.
- Passed: [`python -m pytest --strict-markers tests/test_sdn_queries.py -m hardware -v -s`](../../../../docs/SdnApiSpec.md#live-integration-test) on the user-confirmed exclusive read-only rig, with the existing fixed source `0x000001` confirmed unused and UART settings confirmed by the operator. The two-second deadline passed for both calls: position 0.122 s and status 0.228 s, including any bus pacing. The TCP session closed normally.
- Not run: Separate EX02 example (different motor), independent RS-485 capture/serial-settings measurement, DC02 identity and capabilities checks, movement, commissioning, other profiles, browser integration, and later milestones. TCP bytes captured at the application boundary are not independent electrical evidence. This work verifies the live communication portion of H02, not full Milestone 2 acceptance.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi](../../../../curtain_control_app/sdn_api.py) | Modified | Correct ST30 reply addressing and guard query correlation and bus timing. |
| [Isolated protocol tests](../../../../tests/test_sdn_protocol.py) | Created | Check golden requests and replay real gateway reply bytes with isolated fault cases. |
| [Hardware query test](../../../../tests/test_sdn_queries.py) | Modified | Restore test collection and report measured call durations with a bounded reply deadline. |
| [SdnApi service specification](../../../../docs/SdnApiSpec.md) and [Milestone 2 protocol](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi) | Modified | Document observed reply-field direction and the verified test procedure. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record scope and verification. |

### Key decisions

- Keep the transmit bytes and the two-second default unchanged. The gateway capture showed `F3 F4 FD 00 00 01 91 86 F9 04 F5` for the position request and `F1 F4 FD 00 00 01 91 86 F9 04 F3` for status; replies have the encoded motor field `91 86 F9` first and the controller field `00 00 01` second. The complete captured replies are stored as regression fixtures in the [isolated tests](../../../../tests/test_sdn_protocol.py).
- Stop after the third cycle because the routine query path passed isolated and live verification. Enabling the remaining target methods requires confirmed command profiles/fixtures and review; live movement and commissioning remain disabled for this work.
