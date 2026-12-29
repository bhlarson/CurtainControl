**Owner:** Brad Larson

# Document the picocom position check

Date: 2026-12-29 (UTC)
Request/scope: Add the previously prepared read-only motor position query to the Raspberry Pi setup guide. Documentation only.
Work: Explicit documentation request; [gateway verification boundary](../../../../docs/Ser2netSpec.md#use).
Module(s): ser2net setup documentation; no runtime changes.
Baseline: Git `35886a0` plus existing README and report edits.
Execution: PACR; up to 3 cycles; short; uncommitted. Model version not available.
Status: Documentation checks passed; live check not run; human acceptance pending.

### Final results

- Outcome: Step 4 provides the read-only `GET_MOTOR_POSITION` fixture, picocom file-send instructions, serial ownership precautions, and cleanup. The gateway YAML is unchanged.
- Verification: A focused PowerShell check confirmed the exact 11-byte frame and checksum, paired code fences, steps 1-8, unchanged gateway YAML, and scoped README whitespace. No live console or hardware check was run.
- Status: One cycle completed (maximum three); documentation complete and human acceptance pending.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [Raspberry Pi setup guide](../../../../README.md#set-up-ser2net-on-raspberry-pi) | Modified | Document the direct picocom position query. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created, respectively | Record documentation verification. |

### Key decisions

- Send the fixture from a binary file, not as typed hex. Keep the direct serial check separate from SI06 evidence through ser2net.