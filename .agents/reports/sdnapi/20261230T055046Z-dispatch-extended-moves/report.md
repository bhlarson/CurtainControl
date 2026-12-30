**Owner:** Brad Larson

# Dispatch extended ST30 movements

Date: 2026-12-30 (UTC)
Request: Implement all absolute and relative move types, including pulses and IP, in 1-2 PACR iterations and verify live.
Model: Exact identifier unavailable.
Work: [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi); continuation of [extended codec verification](../20261230T054221Z-verify-extended-move-codecs/report.md).
Modules: SdnApi, protocol tests, and SdnApi specification. No Controller contract change.
Baseline: `a551776` and existing worktree changes.
Execution: PACR; one completed cycle (budget 1-2); short; uncommitted.
Status: Loopback verified; live movement not run; human acceptance pending.

Iteration 1 plan: Reuse the codec and serialized write path for extended commands. Retain the profile gate by requiring an exact motor, mode, and value approval for extended moves. Verify full frame bytes, receipt and no-write rejections offline. Live cases require independently verified motor profile and travel limits; do not infer these from address or wire-field bounds.

### Final results

- Both entry points dispatch their entire base ST30 function set. Absolute IP/pulses and relative moves require exact caller-supplied `VerifiedMove` evidence; the existing limit, percentage, stop, and Controller call paths are unchanged. This is a caller attestation, not a profile probe or hardware interlock.
- Passed: focused `tests/test_sdn_protocol.py` movement suite (13 passed, 9 deselected). Checked all eleven full request frames on local TCP and exact-write receipts; misbound motor, opcode family, value, and absent evidence produce no writes.
- Not run: live motion. No verified per-device preset positions, pulse coordinate and travel limits, or timed-move acceptance ranges were supplied. A percentage tolerance and motor addresses alone are not authorization to choose these values. No physical command was sent; stopped after the first cycle pending rig data.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi](../../../../curtain_control_app/sdn_api.py) | Modified | Dispatch extended moves through the existing bus writer. |
| [Protocol tests](../../../../tests/test_sdn_protocol.py) | Modified | Check exact full frames and no-write rejection over loopback. |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#absolute-and-relative-moves) | Modified | Document evidence and the implemented call signatures. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record verification and remaining blockers. |
