**Owner:** Brad Larson

# Specify SdnApi functions and wire framing

Date: 2026-12-29 (UTC)
Request/scope: Add the proposed functional and passive receive APIs and a JavaScript-compatible bit/byte format to the SdnApi specification. Documentation only.
Work: Explicit specification request; [SdnApi interface](../../../../docs/SdnApiSpec.md#interface) and [Milestone 2](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi).
Module(s): SdnApi.
Baseline: Git `a089433` plus existing SdnApi wording and report edits.
Execution: PACR; up to 3 cycles; short; uncommitted.
Status: Documentation checks passed; live behavior not tested; human acceptance pending.

### Final results

- Outcome: Added the fixed target API, passive keypad and bus observations, and a bit/byte table for JavaScript-compatible ST30 framing. Existing milestone acceptance remains controlling.
- Verification: A focused PowerShell check verified API and framing coverage, 23 links, and the independently computed example bytes and checksum. Scoped whitespace passed. Implementation and milestone requirement files did not change; no runtime or rig was used.
- Status: One cycle completed (maximum three); specification ready for human review. Implementation and live verification remain outside scope.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#interface) | Modified | Specify typed operations, receive events, and frame compatibility. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created, respectively | Record documentation verification separately from live evidence. |

### Key decisions

- Treat the functional surface as a target proposal and preserve demonstrated JavaScript transmission behavior over conflicting wire encodings. Keep unverified opcodes and device input semantics disabled or explicitly unknown.