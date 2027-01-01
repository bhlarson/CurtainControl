**Owner:** Brad Larson

# Prepare move frames with the canonical encoder

Date: 2026-12-30 (UTC)
Request/scope: "update SdnApi.move to use SdnApi.somfy_msg to prepare the smofy message replacing its current implementation." Update only the `move()` dispatch path; preserve move validation, wire bytes, transmission behavior, and receipt.
Model: Exact identifier unavailable.
Work: User-requested SdnApi implementation task; [Milestone 2 SDN framing](../../../../docs/curtain-control-requirements.md#sdn-protocol), [SdnApi SomfyMsg format](../../../../docs/SdnApiSpec.md#somfymsg-format). No separate stable task ID exists.
Modules: SdnApi and its focused protocol tests.
Baseline: `1a1c32a0f1142edaf48621758b5e6a1ef8ee8360`; clean worktree before this task.
Execution: PACR; up to 3 cycles; short; uncommitted.
Status: One cycle completed; requested frame behavior verified; human acceptance pending.

### Iteration 1 plan

- Expected behavior: `move()` builds the complete `CTRL_MOVETO` frame with `SdnApi.somfy_msg(CONTROLLER_ADDRESS, motor, command, logical_data)` and sends those immutable bytes unchanged. Existing validation, bus arbitration, pacing, collision rejection, and receipt metadata remain unchanged. Other command paths are out of scope.
- Verification: run the existing exact-frame movement and invalid-move loopback tests in `tests/test_sdn_protocol.py`; then run the focused protocol test module if the targeted checks pass. No physical device or live gateway test is authorized or needed for this local frame-preparation change.
- Impact/testing: movement frame construction and its protocol loopback coverage are affected; relative move, stop, wink, queries, and hardware behavior are regression considerations but not intended to change.

### Final results

- Outcome: `move()` now prepares its `CTRL_MOVETO` frame with `SdnApi.somfy_msg()` and uses shared frame dispatch for bus sending and receipt creation. Payload validation and wire format are unchanged.
- Verification:
  - Passed: `python -m compileall -q curtain_control_app\sdn_api.py`; Pylance file syntax check; `git diff --check`.
  - Passed: project-environment `python -m pytest --strict-markers -q --tb=short tests\test_sdn_protocol.py -k "st30_move_payloads or move_and_stop"` (12 passed).
  - Failed: adding `invalid_and_deferred_moves` to that selector gives 12 passed and 1 failed. The existing assertion expects an unverified absolute IP move to raise, but current move validation accepts it; this change does not alter that validation path.
  - Failed: `python -m pytest --strict-markers -q --tb=short tests\test_sdn_protocol.py -k "not invalid_and_deferred_moves"` gives 18 passed and 3 failed because `scripts.sdn_api` rejects the test's `--confirm-legacy-source-unused` / `--confirm-motion` CLI arguments. These CLI and validation issues are outside the requested frame-preparation scope and remain unresolved.
  - Not run: live gateway or physical hardware checks; neither is needed nor authorized for this local implementation change.
- Status: One PACR cycle completed. The exact movement-frame checks passed; unrelated pre-existing suite failures remain. No further cycle was needed for the requested change. Human acceptance is pending.

### Artifacts changed

| Artifact (linked path) | Change | Purpose |
| --- | --- | --- |
| [SdnApi implementation](../../../../curtain_control_app/sdn_api.py) | Modified | Prepare the absolute move frame with the canonical encoder and share frame dispatch. |
| [Report index](../../README.md) | Modified | Register this task report. |
| [This report](report.md) | Created | Record scope, verification, limitations, and acceptance status. |

### Key decisions

- Extract shared encoded-frame sending into `_dispatch_frame()` so `move()` can call the canonical encoder directly without duplicating bus arbitration or receipt handling.
- Leave the unrelated move-validation and CLI-test failures unchanged; they predate and are independent of frame preparation.
