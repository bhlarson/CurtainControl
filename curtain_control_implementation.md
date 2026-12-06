# Initial system implementation

Scope: the specification's **Initial System Definition**, before numbered Phase 1. Four Plan -> Act -> Critique -> Revise (PACR) iterations implement, verify, and repair this foundation. No hardware or weather-provider calls are part of this work. The earlier complete-system iteration history does not describe the current workspace; the seven numbered phases remain separate acceptance work.

## Iteration 1 — Configuration foundation

**Plan.** Inspect existing code and retain useful later-module models and the atomic-write helper. Allow the initial system to load minimal YAML without serial, location, state, scheduling, or provider dependencies. Keep credentials separate. Verify configuration failures, persistence, and common conventions.

**Act.** Added initial settings, safe YAML loading, atomic YAML persistence, UTC/SDN-hex helpers, secret-free errors, minimal configuration/credential examples, and separate initial/development/future dependency lists. Deferred the retained cron dependency until a cron rule is validated. Removed obsolete browser-authentication settings. Added configuration tests.

**Critique.** First run: 2 passed, 12 fixture setup errors because the sandbox could not use the default pytest temporary/cache directories; no configuration assertions failed. Existing `.venv` had packages but its base Python installation was missing. Downloaded official portable CPython 3.12.4 into ignored `.runtime/` and pointed it at the existing local packages. This is a local test workaround, not an application dependency.

**Revise.** Used a fresh workspace-local pytest temporary directory and disabled the inaccessible cache. Command: `.runtime/python/python.exe -m pytest tests/test_initial_config.py -q -p no:cacheprovider --basetemp=.runtime/test-iteration-1`. Result: **14 passed**. Minimal YAML creates no state/trace files; invalid/unsafe YAML fails; failed writes preserve the accepted document; credentials stay masked; UTC and public hex helpers normalize/reject as specified.

## Iteration 2 — Application and browser foundation

**Plan.** Implement main.py, static assets, initial configuration API, UTC runtime logs, and simple success/failure startup. Exercise production routes without authentication and without later-module construction.

**Act.** Added FastAPI application/static assets, CLI default/override paths, GET/PUT /config, UTC file logging, fatal startup checks, and simple cleanup. The initial composition reads no provider credentials. Configuration API writes YAML before replacing live settings; listener host/port changes report `restart_required` and take effect on the next start. Added route, startup, logging, isolation, and persistence tests.

**Critique.** First run: 24 passed, 1 failed. The subprocess isolation check exposed an incorrect portable-runtime search path: pytest supplied the repository path, but a standalone subprocess could not import config.py. Static/API/logging assertions passed. One third-party Starlette warning recommends a future test-client migration from httpx; it is not a product failure.

**Revise.** Corrected the ignored portable runtime's search paths to absolute project/package locations. Reran with a fresh workspace-local temporary directory: `.runtime/python/python.exe -m pytest tests/test_initial_config.py tests/test_initial_app.py -q -p no:cacheprovider --basetemp=.runtime/test-iteration-2-revised`. Result: **25 passed**, one third-party deprecation warning. `node --check static/js/app.js` passed. No application change was needed for the environment failure.

## Iteration 3 — Executable example and functional acceptance

**Plan.** Execute CASE-EX01 against production components, run a real local HTTP process, test configuration/API/restart and startup failure behavior, review dependencies, and document runnable commands and limitations.

**Act.** Added CASE-EX01 as `examples/initial_system.py`, linked to an automated test. Added real loopback HTTP/process tests for static serving, accepted/rejected API changes, restart persistence, invalid startup, log-open failure, and occupied-port failure. These use temporary configuration/logs and no device/provider endpoints.

**Critique.** Initial full acceptance: **29 passed** in 6.31 seconds (one third-party deprecation warning). CASE-EX01 also passed as a standalone module. Added an actual headless-browser check to cover JavaScript execution and safe title rendering. Its first run failed before page load because sandbox restrictions blocked Chrome's GPU subprocess; the other four functional tests passed. Whitespace review found mixed line endings in the new `.gitignore` entries. The initial settings/API choices also needed explicit documentation in the spec.

**Revise.** Reran the browser case with approved process access, using an isolated test browser profile: **1 passed**, 4 deselected, in 3.27 seconds. It verified configuration fetching, ready status, and escaped rendering of a title containing markup characters. Preserved original `.gitignore` content/line endings while adding clean ignore entries, documented the initial schema and restart behavior in the spec, and added setup/API/example instructions. Final combined verification is recorded below.

## Acceptance mapping

| Case | Evidence |
|---|---|
| CASE01 — File/dependency boundary | Import guard rejects later-module/provider/serial/SQL imports; static assets and initial API serve without browser credentials. |
| CASE02 — YAML/startup | Minimal/default settings, invalid/unsafe YAML and settings, missing assets, failed log initialization, missing inactive credentials, and real occupied-port failure. |
| CASE03 — API/file configuration | YAML round trip, invalid and failed writes preserve file/live settings, external edits wait until restart, real HTTP persistence across process restart, listener changes report restart required. |
| CASE04 — Executable baseline | CASE-EX01, real HTTP tests, production JavaScript in headless Chrome, UTC logs, and lifespan cleanup releasing the log file. |
| CASE05 — Common conventions | Aware timestamps normalize to UTC; naive timestamps and decimal/public numeric SDN addresses are rejected by shared helpers. The initial system has no device-address API fields. |

## Verification status and limits

- Final full suite: **30 passed**, zero failed/skipped, one third-party deprecation warning, in **9.44 seconds**. Command: `.runtime/python/python.exe -m pytest -q -p no:cacheprovider --basetemp=.runtime/test-final-acceptance`, run with approved browser subprocess access.
- Standalone CASE-EX01: passed using `.runtime/python/python.exe -m examples.initial_system --work-dir .runtime/case-ex01`.
- JavaScript syntax: passed using `node --check static/js/app.js`.
- Runtime: portable CPython 3.12.4 with existing repository virtual-environment packages. A fresh dependency installation and Raspberry Pi deployment were not run.
- Verified package versions: FastAPI 0.142.2, Starlette 1.7.0, Uvicorn 0.54.0, Pydantic 2.13.5, PyYAML 6.0.3, pytest 9.1.1, httpx 0.28.1.
- One installed Starlette dependency emits a TestClient/httpx migration warning; application and browser assertions pass. No warning was suppressed.
- Initial settings support only schema version and web host/port/title; unknown later-feature sections fail explicitly rather than activating incomplete integrations. Configuration PUT is full replacement. No separate composition mechanism was introduced.
- Provider secrets loader/models remain available, tested for safe parsing/masking, and unused by this initial composition. Earlier complete-system models remain reusable; their integration and device conventions require their later phase acceptance.
- The browser check uses a real local server. Test processes are terminated in cleanup; graceful close is separately verified via the application lifespan. No hardware/provider traffic, numbered-phase acceptance, or fidelity/learning pass is claimed.
- User configuration JSON files and retained serial/SDN/controller/simulator code were not deleted or regenerated. No commit or deployment was performed.

## Iteration 4 - Entry-point and startup regression repair

**Plan.** Resume from the current source and specification, preserving the user's revised initial-system composition and debugging options. Hypothesis: tests/examples still use the public `main(argv)` contract and an obsolete executable path, while the current function accepts only an argparse namespace, ignores YAML listener settings, and discards the exit status. Use the existing CLI/application and real-process tests to discriminate these failures before considering later phases.

**Act.** Restored `main(argv)` with namespace compatibility; introduced `run_server(app, settings)` using `uvicorn.Server` so listener host/port come from validated YAML and startup success is observable; propagated the result through `sys.exit`. Updated test imports/subprocess commands to `curtain_control.py`, the current specified entry point. Added a regression proving a YAML-configured listener reaches the server unchanged. Updated launch documentation rather than recreating the obsolete entry point.

**Critique.** First focused run: **11 passed**. The full run then exposed the discarded process exit status: **28 passed, 2 failed** (invalid startup and occupied-port startup returned zero). After propagating `main`'s result, the five functional tests passed, including real HTTP restart and production JavaScript execution in the installed headless browser. The new YAML-listener regression passed with the application suite (**12 passed**).

**Revise.** Final command: `.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider --basetemp=.runtime/retry-acceptance-final`. Result: **31 passed, zero failed/skipped**, one Starlette TestClient/httpx deprecation warning, in **12.32 seconds**. Standalone `.venv/Scripts/python.exe -m examples.initial_system --work-dir .runtime/retry-example-final` passed CASE-EX01. `node --check static/js/app.js` passed. The virtual-environment interpreter worked in this run; the portable-runtime workaround above is historical. The standalone example also emitted an environment-level FastAPI telemetry configuration warning; it did not fail acceptance.

**Remaining gaps.** This is not full seven-phase acceptance. Phase 1 serial diagnostics, subsequent protocol/controller/simulator/scheduling/weather/reporting integration, and real hardware evidence remain pending. Existing local CLI defaults (`config/config.yaml`, `creds.yaml`, `log/log.yaml`) are preserved and differ from the specification's production `/etc/curtain-control/` defaults; explicit production paths are supported. Existing `--host`, `--port`, and `--reload` parser flags are not used by the restored YAML-driven server path. Optional debugger startup was not exercised; editor diagnostics report `debugpy` unavailable. No physical port was opened, and no simulator-fidelity or hardware pass is claimed.

**Next iteration.** Start Phase 1 with deterministic driver tests and diagnostic integration; real SI06 acceptance requires an explicitly configured, approved read-only rig. Do not wire retained future modules into the initial application or claim their presence establishes acceptance.
