**Owner:** Brad Larson

# Make SdnApi a real ser2net client

Date: 2026-12-29 (UTC)
Request/scope: Use the endpoint constructor from the module spec and remove configuration, simulation, and recording from the runtime SdnApi class. Preserve application configuration and later-milestone files.
Work: Explicit request; [SdnApi interface](../../../../docs/SdnApiSpec.md#interface).
Module(s): SdnApi and the read-only example and tests.
Baseline: Git `785ede6` plus existing read-only query work and module spec edits.
Execution: PACR; up to 3 cycles; short; uncommitted.
Status: Isolated tests passed; live rig not run; human acceptance pending.

### Final results

- Outcome: `SdnApi` constructs its own TCP backend from `address` and `port`. An optional controller node address preserves operation on buses where the legacy default is already in use. Start, close, and reconnect no longer take simulation state or own recorder lifecycle.
- Verification: The focused loopback suite passed. A fresh interpreter confirmed the constructor signature, disconnected state, and absence of configuration and simulator imports. `python -B -m pytest -q -p no:cacheprovider` passed 38 tests and 8 subtests, with dependency deprecation warnings. Scoped whitespace passed. The live gateway was not contacted.
- Status: One cycle completed (maximum three). The initial composition and application configuration schemas remain unchanged. Later simulation and recording milestone text that assumes injection into SdnApi requires separate reconciliation.

### Artifacts changed

| Artifact | Change | Purpose |
| --- | --- | --- |
| [SdnApi](../../../../curtain_control_app/sdn_api.py) | Modified | Own strictly a real TCP gateway session and remove simulation and recording state. |
| [Read-only example](../../../../examples/sdn_read_only.py) and [query tests](../../../../tests/test_sdn_queries.py) | Modified | Use the endpoint constructor and `close()`. |
| [SdnApi specification](../../../../docs/SdnApiSpec.md#interface) | Modified | Document the constructor and its real-gateway boundary. |
| [Report index](../../README.md) and [this report](report.md) | Modified and created | Record isolated verification and pending acceptance. |

### Key decisions

- Keep the gateway network address distinct from the logical controller SDN address. Keep simulation and recording outside SdnApi without deleting existing application settings or later-stage code.