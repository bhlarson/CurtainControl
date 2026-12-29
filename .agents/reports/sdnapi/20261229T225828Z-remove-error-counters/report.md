**Owner:** Brad Larson

# Remove SdnApi error counters

Date: 2026-12-29 (UTC)
Request/scope: Remove the error and event-drop tallies from SdnApi without adding a new error management policy.
Work: Explicit request; [SdnApi interface](../../../../docs/SdnApiSpec.md#interface).
Module(s): SdnApi.
Baseline: Git `785ede6` plus existing uncommitted SDN changes.
Execution: PACR; one cycle completed, short; uncommitted.
Status: Non-live suite passed; live test skipped; human acceptance pending.

### Final results

- Outcome: Removed `invalid_replies`, `timeouts`, and `dropped_events`. Retained typed timeout and link errors, raw-frame delivery for unsupported feedback, and frame identity and parser counters.
- Verification: An offline constructor check confirmed the three attributes are absent. The strict-marker regression run reported 36 passed and one live test skipped. No network connection was opened for SDN testing.
- Status: One cycle completed with no remaining implementation work for the requested counter removal.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi](../../../../curtain_control_app/sdn_api.py) | Modified | Remove API-level tallies. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record scope and verification. |

### Key decisions

- Preserve existing error and event handling; do not add a new management policy or remove parser diagnostics and frame ordering from this scope.