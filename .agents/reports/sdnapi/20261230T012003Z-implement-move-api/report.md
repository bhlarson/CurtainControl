**Owner:** Brad Larson

# Implement the consolidated SdnApi move API

Date: 2026-12-30 (UTC)
Request: "Implement, verify, and document the updated StnApiSpec in 2-3 PACR iterations" (tagged `scripts/sdn_api.py`).
Model: Exact model identifier not available to this session.
Work: [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi), consolidated movement signatures (SDN-001/002, S01-S04).
Modules: SdnApi, its command-line script, and protocol tests. Keep the retained Controller contract unchanged.
Baseline: `088e28b`; [approved documentation request and API design](../20261230T011302Z-consolidate-move-api/report.md).
Execution: PACR; 2 cycles completed (budget 2-3); short; uncommitted.
Status: Isolated and live read-only checks passed; physical motion blocked at preflight; human acceptance pending.

Iteration 1 plan: Implement the verified absolute modes and stop for a single motor over the existing serialized write path. Deferred move types must fail before I/O. Verify exact wire frames and receipt semantics against independent fixtures over loopback. Do not replace the retained Controller group/capability policy or send physical movement without separate rig approval.

### Final results

- Implemented `move()` for percentage (default) and both limits, and `stop()`, with a transmission-only receipt. `relative_move()` exposes the documented types but rejects them before I/O, as do absolute IP and pulse modes. No new movement mode was enabled and the retained Controller `send()` behavior was preserved.
- Passed: `python -m pytest -q --strict-markers` with live opt-in off: 45 passed, one hardware test skipped. Loopback checks covered exact supported wire frames, no bytes for invalid/deferred requests, unchanged query behavior, and the script allowing a move only on stopped feedback. A separate CLI loopback check also passed for default read-only operation and the explicit motion opt-in requirement.
- Passed: `python -m pytest --strict-markers tests/test_sdn_queries.py -m hardware -q -s` on the approved rig, `192.168.1.89:2000`, motor `0x06796E`, with a two-second reply timeout. Call durations were 0.103 s (position) and 0.218 s (status).
- Not run: The approved 33% movement (0-100% travel range, ten-second verification window) stopped at read-only preflight. The motor reported 99% and `blocked`; no move was transmitted. The script now rejects that state as well. Do not retry until the blocked indication has been resolved and the rig is rechecked. Deferred modes, independent electrical capture, and full milestone acceptance were not verified.

### Artifacts changed

| Artifact (linked path) | Change | Purpose |
| --- | --- | --- |
| [SdnApi](../../../../curtain_control_app/sdn_api.py) | Modified | Add mode selection and reuse serialized transmit behavior. |
| [SDN script](../../../../scripts/sdn_api.py) | Modified | Default to read-only and require explicit motion approval and stopped feedback. |
| [Protocol tests](../../../../tests/test_sdn_protocol.py) | Modified | Verify command frames, zero-write rejections, and CLI preflight using loopback. |
| [SdnApi specification](../../../../docs/SdnApiSpec.md) | Modified | Distinguish implemented signatures, transport receipts, and deferred modes. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record the implementation and verification limits. |

### Key decisions

- A receipt confirms a completed TCP write, not acknowledgment or physical position. The diagnostic CLI does not label a receipt as a completed move.
- Keep native groups on the existing Controller-authorized path. New direct functions address one approved ST30 motor; IP, pulse, relative, wink, and commissioning operations need separate device-profile evidence and acceptance.
