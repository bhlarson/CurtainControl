**Owner:** Brad Larson

# Document the legacy SDN request encoder

Date: 2026-12-30 (UTC)
Request: Add the fixed serial-controller source address and translate JavaScript `SomfyMsg` into a Python example in the SdnApi specification.
Model: Exact model identifier not available to this session.
Work: Documentation clarification for [Milestone 2 SDN framing](../../../../docs/curtain-control-requirements.md#sdn-protocol).
Modules: SdnApi specification only.
Baseline: `088e28b` and existing worktree edits.
Execution: PACR; one documentation cycle; short; uncommitted.
Status: Documentation reviewed; human acceptance pending.

### Final results

- The specification distinguishes the fixed point-to-point source from the gateway IP and the native group source. The reference encoder shows address order, inversion, length, and checksum without changing runtime behavior.
- The documented frame was checked against the [existing position-request fixture](../../../../tests/test_sdn_protocol.py). No live or hardware checks were run for this documentation-only task.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#python-equivalent-of-somfymsg) | Modified | Show the controller address and reference request encoder. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record the scope and verification. |
