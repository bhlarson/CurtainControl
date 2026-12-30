**Owner:** Brad Larson

# Remove the motion-status dispatch prerequisite

Date: 2026-12-30 (UTC)
Request: Remove the specification requirement to check motion status before requesting a move.
Model: Exact identifier unavailable.
Work: [SdnApi motion preflight follow-up](../20261230T040200Z-revise-motion-preflight/report.md).
Modules: SdnApi specification only.
Baseline: `025631a` plus existing worktree changes.
Execution: PACR; one documentation cycle; short; uncommitted.
Status: Specification updated; executable preflight unchanged.

### Final results

- Specified status-independent dispatch for approved move and wink requests. Preserved rig approval, device protections, and stopped feedback for verifying completion of a position move.
- Reviewed the [target API and Sunroom case descriptions](../../../../docs/SdnApiSpec.md). No code tests ran and no hardware was contacted. Future implementation must distinguish the absence of a status prerequisite from permission to proceed against a known fault.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi specification](../../../../docs/SdnApiSpec.md) | Modified | Remove the required pre-dispatch motion-status poll. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record scope and verification limits. |
