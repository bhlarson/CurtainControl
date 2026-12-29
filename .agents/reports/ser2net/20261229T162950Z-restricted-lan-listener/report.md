**Owner:** Brad Larson

# Document restricted LAN access to ser2net

Date: 2026-12-29 (UTC)
Request/scope: Update the Raspberry Pi setup guide to permit direct access from authorized LAN computers. Documentation only.
Work: Explicit README request; [gateway contract](../../../../docs/Ser2netSpec.md#interface).
Module(s): ser2net setup documentation only.
Baseline: Git `724ac63` plus the existing startup guide and report edits.
Execution: PACR; up to 3 cycles; short; uncommitted. Model version not available.
Status: Documentation checks passed; live access not tested; human acceptance pending.
Related reports: [Port discovery and startup](../20261229T162120Z-port-discovery-and-startup/report.md).

### Final results

- Outcome: The setup example binds ser2net to `192.168.1.89:2000` and requires restricting authorized client IP addresses before starting or restarting it. Loopback and SSH remain the alternative.
- Verification: A focused PowerShell check passed for the example address, serial/client limits, firewall guidance, endpoint instructions, Markdown fences, and scoped diff whitespace. No Pi, firewall, or live network changes were made or tested.
- Status: One cycle completed (maximum three). Documentation complete; human acceptance pending.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [Raspberry Pi setup guide](../../../../README.md#set-up-ser2net-on-raspberry-pi) | Modified | Document restricted direct access and consistent startup/client instructions. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created, respectively | Record documentation verification. |

### Key decisions

- Bind only the Pi's LAN address and require firewall restrictions, since the single-client limit is not authentication.