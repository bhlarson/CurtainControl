**Owner:** Brad Larson

# Document direct LAN SDN verification

Date: 2026-12-29 (UTC)
Request/scope: Replace the SSH tunnel walkthrough with direct LAN instructions and a command-line read-only SDN check. Documentation only.
Work: Explicit README request; [gateway verification requirements](../../../../docs/Ser2netSpec.md#use).
Module(s): ser2net setup documentation only.
Baseline: Git `724ac63` plus prior README and report edits.
Execution: PACR; up to 3 cycles; short; uncommitted. Model version not available.
Status: Loopback probe passed; live SDN check not run; human acceptance pending.
Related reports: [Restricted LAN listener](../20261229T162950Z-restricted-lan-listener/report.md).

### Final results

- Outcome: Steps 8-9 describe direct LAN reachability and a one-shot binary position query. The YAML example uses explicit mapping braces to keep both endpoint keys in the connection block.
- Verification: Executed the README PowerShell snippet against a test-owned loopback TCP listener after replacing the endpoint. Exact TX bytes, RX from a two-write synthetic reply, and socket cleanup passed. LAN mapping and scoped whitespace checks passed. No live ser2net service or serial adapter was contacted.
- Status: One cycle completed (maximum three). Documentation complete; human acceptance and live rig verification pending.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [Raspberry Pi setup guide](../../../../README.md#set-up-ser2net-on-raspberry-pi) | Modified | Describe direct access and a read-only command-line check. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created, respectively | Record isolated verification separately from live results. |

### Key decisions

- Keep TCP reachability and SDN reply evidence distinct. Send one exact binary fixture, with bounded waits and no retry.