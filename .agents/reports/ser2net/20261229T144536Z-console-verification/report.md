**Owner:** Brad Larson

# Specify ser2net console verification

Date: 2026-12-29 (UTC)
Request/scope: Specify the Python ser2net console client and its integration checks, without implementing the script or tests.
Work: Explicit specification request under [Milestone 1](../../../../docs/curtain-control-requirements.md#milestone-1-serialrs485-interface--web-server--web-client); see [Console Verification](../../../../docs/Ser2netSpec.md#console-verification).
Module(s): ser2net; no runtime modules changed.
Baseline: Git `35886a0` plus existing working-tree edits, including the Console Verification heading.
Execution: PACR; up to 3 cycles; short; uncommitted. Model version not available.
Status: Documentation checks passed; integration not run; human acceptance pending.

### Final results

- Outcome: Specified hex TX/RX, console lifecycle, and three integration cases for the actual console executable, including a separately authorized real serial exchange.
- Verification: Focused PowerShell checks passed for the acceptance boundary, report presence, new-section whitespace, and no changes under `scripts/` or `tests/`. The full file whitespace check flagged an existing trailing blank line, which was left unchanged. No console, serial, or gateway behavior was executed.
- Status: One cycle completed (maximum three); documentation complete. Implementation, rig authorization, and human acceptance remain pending.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [Gateway specification](../../../../docs/Ser2netSpec.md#console-verification) | Modified | Define console behavior and integration criteria. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created, respectively | Record documentation verification separately from live results. |

### Key decisions

- Use hex lines to preserve arbitrary bytes while letting Enter delimit console input without adding bytes to the stream.
- Keep the actual console subprocess in both isolated and rig tests; require separate live opt-in and do not substitute console evidence for production backend acceptance.