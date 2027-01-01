# PACR reports

Keep one report per qualifying task using the [PACR persistence rules](../methods/pacr.md#destination-and-persistence) and [report template](../templates/pacr-report.md). Store supporting evidence beside the report only when needed. Reports record results and decisions; they do not define requirements or establish human acceptance.

## Report index

| Date (UTC) | Task | Module | Format | Verification | Human acceptance | Report | Commit/PR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-26 | Establish PACR defaults and report storage | `_shared` | Short | Documentation checks passed | Pending | [Report](_shared/20261226T052117Z-pacr-default-and-reporting/report.md) | Uncommitted |
| 2026-12-26 | Place CurtainController below MQTT | `_shared` | Short | Documentation checks passed | Pending | [Report](_shared/20261226T053027Z-controller-below-mqtt/report.md) | Uncommitted |
| 2026-12-29 | Specify ser2net console verification | ser2net | Short | Documentation checks passed; integration not run | Pending | [Report](ser2net/20261229T144536Z-console-verification/report.md) | Uncommitted |
| 2026-12-29 | Document the picocom position check | ser2net | Short | Documentation checks passed; live check not run | Pending | [Report](ser2net/20261229T161638Z-picocom-position-check/report.md) | Uncommitted |
| 2026-12-29 | Document ser2net port discovery and startup | ser2net | Short | Documentation checks passed; live startup not run | Pending | [Report](ser2net/20261229T162120Z-port-discovery-and-startup/report.md) | Uncommitted |
| 2026-12-29 | Document restricted LAN access to ser2net | ser2net | Short | Documentation checks passed; live access not tested | Pending | [Report](ser2net/20261229T162950Z-restricted-lan-listener/report.md) | Uncommitted |
| 2026-12-29 | Document direct LAN SDN verification | ser2net | Short | Loopback probe passed; live SDN check not run | Pending | [Report](ser2net/20261229T170754Z-direct-lan-sdn-probe/report.md) | Uncommitted |
| 2026-12-29 | Clarify SdnApi communication directions | sdnapi | Short | Documentation checks passed | Pending | [Report](sdnapi/20261229T185945Z-interface-directions/report.md) | Uncommitted |
| 2026-12-29 | Specify SdnApi functions and wire framing | sdnapi | Short | Documentation checks passed; live behavior not tested | Pending | [Report](sdnapi/20261229T203749Z-functions-and-wire-framing/report.md) | Uncommitted |
| 2026-12-29 | Specify SdnApi address input formats | sdnapi | Short | Documentation checks passed | Pending | [Report](sdnapi/20261229T212741Z-address-input-formats/report.md) | Uncommitted |
| 2026-12-29 | Implement Sunroom SE1 read-only SDN path | sdnapi | Short | Isolated tests passed; live rig not run | Pending | [Report](sdnapi/20261229T215204Z-sunroom-read-only-query/report.md) | Uncommitted |
| 2026-12-29 | Make SdnApi a real ser2net client | sdnapi | Short | Isolated tests passed; live rig not run | Pending | [Report](sdnapi/20261229T222552Z-real-ser2net-constructor/report.md) | Uncommitted |
| 2026-12-29 | Switch SDN query tests to a live rig | sdnapi | Short | Non-live suite passed; live test skipped | Pending | [Report](sdnapi/20261229T223749Z-live-query-test/report.md) | Uncommitted |
| 2026-12-29 | Limit SdnApi construction to the gateway endpoint | sdnapi | Short | Non-live suite passed; live test skipped | Pending | [Report](sdnapi/20261229T225535Z-endpoint-only-constructor/report.md) | Uncommitted |
| 2026-12-29 | Remove SdnApi error counters | sdnapi | Short | Non-live suite passed; live test skipped | Pending | [Report](sdnapi/20261229T225828Z-remove-error-counters/report.md) | Uncommitted |
| 2026-12-30 | Verify the SdnApi position/status path | sdnapi | Short | Isolated and live read-only tests passed | Pending | [Report](sdnapi/20261230T001743Z-verify-sdnapi-queries/report.md) | Uncommitted |
| 2026-12-30 | Specify SdnApi absolute and relative moves | sdnapi | Short | Documentation reviewed; no hardware run | Pending | [Report](sdnapi/20261230T004611Z-specify-move-functions/report.md) | Uncommitted |
| 2026-12-30 | Specify SdnApi CTRL_WINK | sdnapi | Short | Documentation reviewed; no hardware run | Pending | [Report](sdnapi/20261230T010649Z-specify-ctrl-wink/report.md) | Uncommitted |
| 2026-12-30 | Consolidate SdnApi move signatures | sdnapi | Short | Documentation reviewed; no hardware run | Pending | [Report](sdnapi/20261230T011302Z-consolidate-move-api/report.md) | Uncommitted |
| 2026-12-30 | Implement the consolidated SdnApi move API | sdnapi | Short | Isolated and live reads passed; motion blocked at preflight | Pending | [Report](sdnapi/20261230T012003Z-implement-move-api/report.md) | Uncommitted |
| 2026-12-30 | Document the legacy SDN request encoder | sdnapi | Short | Documentation reviewed; no hardware run | Pending | [Report](sdnapi/20261230T021951Z-document-request-encoding/report.md) | Uncommitted |
| 2026-12-30 | Specify Sunroom live integration cases | sdnapi | Short | Documentation reviewed; no hardware run | Pending | [Report](sdnapi/20261230T024144Z-specify-sunroom-live-cases/report.md) | Uncommitted |
| 2026-12-30 | Implement Sunroom SDN integration cases | sdnapi | Short | Isolated checks passed; live link failed; motion not run | Pending | [Report](sdnapi/20261230T032908Z-implement-sunroom-live-cases/report.md) | Uncommitted |
| 2026-12-30 | Align SDN motion verification with the revised specification | sdnapi | Short | Isolated suite and live reads passed; motion blocked at preflight | Pending | [Report](sdnapi/20261230T035336Z-align-sdn-motion-deadline/report.md) | Uncommitted |
| 2026-12-30 | Revise SDN motion preflight specification | sdnapi | Short | Documentation reviewed; no hardware run | Pending | [Report](sdnapi/20261230T040200Z-revise-motion-preflight/report.md) | Uncommitted |
| 2026-12-30 | Specify destination-independent SDN reception | sdnapi | Short | Documentation reviewed; runtime unchanged | Pending | [Report](sdnapi/20261230T043027Z-remove-reply-destination-filter/report.md) | Uncommitted |
| 2026-12-30 | Implement destination-independent SDN reception | sdnapi | Short | Isolated and live read-only tests passed | Pending | [Report](sdnapi/20261230T043834Z-implement-destination-independent-reception/report.md) | Uncommitted |
| 2026-12-30 | Remove the motion-status dispatch prerequisite | sdnapi | Short | Documentation reviewed; runtime unchanged | Pending | [Report](sdnapi/20261230T044946Z-remove-motion-status-query/report.md) | Uncommitted |
| 2026-12-30 | Verify extended ST30 move encodings | sdnapi | Short | 13 focused tests passed; live enablement pending | Pending | [Report](sdnapi/20261230T054221Z-verify-extended-move-codecs/report.md) | Uncommitted |
| 2026-12-30 | Dispatch extended ST30 movements | sdnapi | Short | 13 loopback checks passed; live motion not run | Pending | [Report](sdnapi/20261230T055046Z-dispatch-extended-moves/report.md) | Uncommitted |
| 2026-12-30 | Verify pulse move compatibility | sdnapi | Short | Offline passed; live preflight lost gateway link | Pending | [Report](sdnapi/20261230T065802Z-verify-pulse-move-compatibility/report.md) | Uncommitted |
| 2026-12-30 | Specify a single outbound SDN encoder | sdnapi | Short | Documentation reviewed; runtime unchanged | Pending | [Report](sdnapi/20261230T185236Z-specify-canonical-somfy-encoder/report.md) | Uncommitted |
| 2026-12-30 | Integrate the canonical SdnApi encoder | sdnapi | Short | 15 focused offline tests passed | Pending | [Report](sdnapi/20261230T185638Z-integrate-somfy-encoder/report.md) | Uncommitted |
| 2026-12-30 | Prepare move frames with the canonical encoder | sdnapi | Short | Move-frame checks passed; unrelated validation/CLI failures remain | Pending | [Report](sdnapi/20261230T191129Z-move-canonical-encoder/report.md) | Uncommitted |
| 2026-12-30 | Frame wink messages with the canonical encoder | sdnapi | Short | Wink loopback, syntax, and diff checks passed | Pending | [Report](sdnapi/20261230T195828Z-wink-canonical-encoder/report.md) | Uncommitted |