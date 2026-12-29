**Owner:** Brad Larson

# Document ser2net port discovery and startup

Date: 2026-12-29 (UTC)
Request/scope: Explain how to identify the SDN serial device and TCP port, configure ser2net YAML, and enable startup on Raspberry Pi. Documentation only.
Work: Explicit README request; [gateway contract](../../../../docs/Ser2netSpec.md#interface).
Module(s): ser2net setup documentation; no runtime changes.
Baseline: Git `724ac63`.
Execution: PACR; up to 3 cycles; short; uncommitted. Model version not available.
Status: Documentation checks passed; live startup not run; human acceptance pending.

### Final results

- Outcome: Steps 5-8 explain serial device identification, active YAML and TCP port selection, boot enablement, and SSH/PuTTY forwarding. The picocom procedure is unchanged.
- Verification: A focused PowerShell check passed for the YAML adapter/listener mapping, boot and tunnel instructions, paired Markdown fences and step numbering, preserved picocom procedure, and scoped diff whitespace. No Raspberry Pi configuration, listener, or serial exchange was changed or tested.
- Status: One cycle completed (maximum three). Documentation complete; human acceptance pending.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [Raspberry Pi setup guide](../../../../README.md#set-up-ser2net-on-raspberry-pi) | Modified | Document port discovery and startup. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created, respectively | Record documentation verification. |

### Key decisions

- Show `/dev/ttyUSB0` in the example while preferring a verified stable device alias for boot. Keep the listener on loopback and distinguish service startup from opening the serial adapter on demand.