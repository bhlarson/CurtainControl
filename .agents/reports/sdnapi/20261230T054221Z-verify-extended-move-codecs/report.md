**Owner:** Brad Larson

# Verify extended ST30 move encodings

Date: 2026-12-30 (UTC)
Request: Implement all absolute and relative moves, verify initial and final feedback live, and document acceptance with ±5% accuracy.
Model: Exact identifier unavailable.
Work: [Milestone 2 SdnApi](../../../../docs/curtain-control-requirements.md#milestone-2-sdnapi), extended move encoding and acceptance definition.
Modules: SdnApi, isolated SDN tests, and SdnApi specification.
Baseline: `a551776` with existing worktree changes.
Execution: PACR; one focused cycle; short; uncommitted.
Status: Offline encoding verified; live enablement and acceptance pending.

### Final results

- Added value validation and payload encoding for the five absolute and six relative ST30 functions. Existing dispatch behavior and the profile gates for IP, absolute pulses, and relative moves are unchanged.
- Defined initial/final feedback and expected results for each live case. The two motor addresses and percentage tolerance were supplied, but preset positions, pulse conventions and travel bounds, and timed endpoints were not. No live tests ran; executable live coverage for the extended matrix remains pending.
- Verification: `python -m pytest -q --strict-markers --tb=short tests/test_sdn_protocol.py -k 'st30_move_payloads or invalid_and_deferred or move_and_stop'`: 13 passed, 9 deselected. The whitespace check reported a pre-existing trailing space on the unrelated CLI description in the working-tree specification; it was left unchanged.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi](../../../../curtain_control_app/sdn_api.py) | Modified | Encode and validate base movement payloads. |
| [Protocol tests](../../../../tests/test_sdn_protocol.py) | Modified | Verify all eleven payloads and preserve no-write tests. |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#live-acceptance-for-each-move-type) | Modified | Document per-type live acceptance. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record scope and limits. |
