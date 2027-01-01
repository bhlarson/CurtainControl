**Owner:** Brad Larson

# Frame wink messages with the canonical encoder

Date: 2026-12-30 (UTC)
Request/scope: "Update SdnApi.wink to use SdnApi.somfy_msg to frame the wink message." Change only wink frame preparation; preserve address validation, byte format, shared dispatch, and receipt behavior.
Model: Exact identifier unavailable.
Work: User-requested SdnApi implementation task; [Milestone 2 SDN framing](../../../../docs/curtain-control-requirements.md#sdn-protocol), [SdnApi SomfyMsg format](../../../../docs/SdnApiSpec.md#somfymsg-format), [CTRL_WINK specification](../../../../docs/SdnApiSpec.md#physical-identification-ctrl_wink-0x05). No separate stable task ID exists.
Modules: SdnApi and its focused protocol test.
Baseline: `1a1c32a0f1142edaf48621758b5e6a1ef8ee8360`; prior task changes in the index/worktree are retained and excluded from this task's delta.
Execution: PACR; up to 3 cycles; short; uncommitted.
Status: One cycle completed; focused checks passed; human acceptance pending.

### Iteration 1 plan

- Expected behavior: `wink()` builds the complete `CTRL_WINK` frame with `SdnApi.somfy_msg(CONTROLLER_ADDRESS, motor, Command.CTRL_WINK, b"")` and sends it through shared frame dispatch. Invalid address behavior and receipt metadata remain unchanged.
- Verification: run `tests/test_sdn_protocol.py::test_wink_sends_one_addressed_frame_with_no_data`, which checks address rejection, the exact 11-byte wink frame, receipt metadata, and no response expectation.
- Impact/testing: wink frame preparation and its isolated loopback test are affected. No physical wink or live gateway test is authorized or needed.

### Final results

- Outcome: `wink()` now prepares its empty-DATA `CTRL_WINK` frame with `SdnApi.somfy_msg()` and sends it through shared frame dispatch. It explicitly rejects the reserved controller address before encoding.
- Verification:
  - Passed: `python -m pytest --strict-markers -q --tb=short tests\test_sdn_protocol.py::test_wink_sends_one_addressed_frame_with_no_data` (1 passed), including invalid addresses, the exact 11-byte frame, and receipt metadata.
  - Passed: Pylance file syntax check and `git diff --check`.
  - Not run: live gateway or physical wink; not needed or authorized for this local frame-preparation change.
- Status: One PACR cycle completed. The first targeted run found that direct frame dispatch bypassed the controller-address rejection; adding the explicit guard resolved the test. Human acceptance is pending.

### Artifacts changed

| Artifact (linked path) | Change | Purpose |
| --- | --- | --- |
| [SdnApi implementation](../../../../curtain_control_app/sdn_api.py) | Modified | Prepare wink frames through the canonical encoder and preserve address rejection. |
| [Report index](../../README.md) | Modified | Register this task report. |
| [This report](report.md) | Created | Record scope, verification, limitations, and acceptance status. |

### Key decisions

- Retain the reserved controller-address check inside `wink()` because direct encoder use bypasses `_dispatch_motor()` and the address parser itself allows that reserved value.
