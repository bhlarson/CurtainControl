**Owner:** Brad Larson

# Consolidate SdnApi move signatures

Date: 2026-12-30 (UTC)
Request: Specify one `move` function for `CTRL_MOVETO` and one `relative_move` function for `CTRL_MOVEOF`, each with a defaulted move type.
Model: Exact model identifier not available to this session.
Work: Documentation clarification for [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi).
Modules: SdnApi specification only.
Baseline: `d41c759` plus existing worktree edits.
Execution: PACR; one documentation cycle; short; uncommitted.
Status: Documentation reviewed; human acceptance pending.

### Final results

- Outcome: The target API groups each opcode's variants under one typed signature. `move()` defaults to absolute percent, as in the supplied worktree draft. `relative_move()` defaults to pulses down and requires an explicit positive distance, rather than starting a preset move without a value. Stop remains a separate command.
- Verification: Reviewed the signatures, default examples, and mode/value mappings against the [Milestone 2 command table](../../../../docs/curtain-control-requirements.md#sdn-protocol). Wire functions and capability gates are unchanged. No code tests or device operations ran for this documentation change.
- Impact: A future implementation and its Controller call sites need tests for mode-specific value validation and explicit checks that a defaulted mode never supplies a movement value by itself.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#absolute-and-relative-moves) | Modified | Consolidate move signatures and specify defaults. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record scope and verification. |
