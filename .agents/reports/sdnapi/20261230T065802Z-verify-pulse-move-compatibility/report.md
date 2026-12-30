**Owner:** Brad Larson

# Verify pulse move compatibility

Date: 2026-12-30 (UTC)
Request: Use pulse moves in the hardware test, accept ±10 pulses or 2% landing error, and compare Python with the authoritative JavaScript encoder.
Model: Exact identifier unavailable.
Work: [Milestone 2 SDN protocol](../../../../docs/curtain-control-requirements.md#sdn-protocol), pulse move-and-restore verification.
Modules: SDN hardware tests and the SdnApi spec; no production dispatch or Controller changes.
Baseline: `a551776` plus existing worktree changes.
Execution: PACR; one completed cycle; short; uncommitted.
Status: Offline checks passed; live attempt blocked by gateway reset before motion; human acceptance pending.

Iteration 1 plan: Run the JavaScript legacy encoder and Python dispatch offline for all three motors, comparing both the original and matching source addresses. Convert the opt-in move test to explicit pulse targets and approved pulse limits, use pulse feedback for both legs, and preserve no blind restore after a fault. Do not send live motion.

### Final results

- Executed the original JavaScript encoder in a local browser with a `Uint8Array` substituted for legacy `Buffer` byte storage. Compared `SetPosition` and source-aligned `SomfyMsg` with the Python dispatch bytes for `0x067944`, `0x067D0E`, and `0x06796E` at 250, 256, and 2500 pulses. With source `0x000002` both encoders matched byte-for-byte in all nine cases. Unmodified JavaScript uses source `0x000001` instead; only offsets 5 (source low byte) and 14 (checksum low byte for these cases) differed. For SE1 at 250 pulses the checksums were `08 23` and `08 24`, respectively.
- Move-and-restore now commands absolute pulses for both legs and accepts the larger of 10 pulses or 2% of the configured pulse span, using fresh position and stopped feedback. It requires explicit per-motor limits and target and skips an initial position at a configured bound rather than using an invalid pulse command to restore it.
- Passed: `pytest --strict-markers -q tests/test_sdn_protocol.py tests/test_sdn_queries.py -k 'st30_move_payloads or move_and_restore'` with live mode off: 11 passed and three hardware cases skipped. Test-double checks verified command mode, target and restore count, tolerance boundaries, and no restore after an out-of-tolerance timeout. No live commands were sent.

### Live follow-up

- The operator approved motor `0x067944`, a 500-pulse target, verified bounds 0–3000 pulses, and ten seconds per leg on `192.168.1.89:2000` using source `0x000002`. The initial position query lost the link; teardown reported a remote TCP reset (`WinError 10054`). The live move/restore case was not entered and no move bytes were sent. Live acceptance remains pending a stable gateway session.
- On the subsequent live jog/move request, the same 500-pulse pytest case again errored at setup: this time the preflight status query lost the link and teardown reported `WinError 10054`. No motion bytes were sent. The requested one-second duration and speed of 10 are not `CTRL_MOVETO` (`0x03`) fields, so no jog test or unsupported payload was added for those inputs.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [Hardware tests](../../../../tests/test_sdn_queries.py) | Modified | Verify live motion using absolute pulse counts when opted in. |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#sunroom-live-integration-cases) | Modified | Document pulse targets, bounds, and tolerance. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record comparison and verification limits. |
