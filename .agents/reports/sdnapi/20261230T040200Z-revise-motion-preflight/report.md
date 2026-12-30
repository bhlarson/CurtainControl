**Owner:** Brad Larson

# Revise SDN motion preflight specification

Date: 2026-12-30 (UTC)
Request: Remove the `stopped` dispatch precondition for wink and move.
Model: Exact identifier unavailable.
Work: Documentation follow-up to [live motion verification](../20261230T035336Z-align-sdn-motion-deadline/report.md).
Modules: SdnApi specification only.
Baseline: `82bc8d2` plus existing SDN edits.
Execution: PACR; one documentation cycle; short; uncommitted.
Status: Documentation reviewed; executable preflight unchanged.

### Final results

- Removed the specification's requirement for `stopped` before wink or move. Kept fault and loss-of-feedback checks and the stopped criterion for verifying a completed position move. No commands were authorized against a blocked or locked motor.
- Reviewed the [specification](../../../../docs/SdnApiSpec.md#sunroom-live-integration-cases) for the distinction between dispatch and completion. Code tests and hardware were not run; the CLI and hardware tests still use the former stopped preflight.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#sunroom-live-integration-cases) | Modified | Separate dispatch preflight from movement completion. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record the documentation-only change. |
