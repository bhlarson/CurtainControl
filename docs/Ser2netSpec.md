# ser2net gateway and TCP byte backend

**Status:** Target for [Milestone 1](curtain-control-requirements.md#milestone-1-serialrs485-interface--web-server--web-client); not implemented or verified by this specification change.

## Description

`ser2net` replaces direct Python ownership of the physical serial device. Run it next to the USB-to-RS485 adapter, which it opens and configures. Milestone 1 diagnostics exercise the asynchronous TCP byte backend directly. In the [target architecture](curtain-control-requirements.md#target-architecture), [SdnApi](SdnApiSpec.md) is the sole authorized gateway client through that backend. CurtainController calls SdnApi privately; MQTT is on the client side of CurtainController. `ser2net` does not handle MQTT, SDN frames, or device state. `SdnSim` replaces the TCP backend in simulation and needs neither a gateway nor an OS serial port.

## Interface

- Real-mode application config supplies an explicit gateway host and TCP port plus finite connection, write, and shutdown deadlines. Use a transparent binary stream, not Telnet/RFC 2217, with no banners or byte translation. No endpoint discovery or mock/simulator fallback.
- The backend exposes `open()`, `read() -> bytes`, `write(bytes)`, and `close()`. No network I/O at construction. Reads return nonempty arbitrary chunks; EOF and socket failures are typed transport errors. Serialize writes. On disconnect, a write that may have left the process is indeterminate; do not replay it. Successful TCP writes do not prove serial transmission, device response, or movement. Close releases pending work within documented deadlines; reconnect starts a new session and must not reuse stale data.
- `ser2net` configuration owns the stable OS adapter path, 4800 baud, 8 data bits, odd parity, one stop bit, disabled flow control, and the adapter's half-duplex direction handling. Keep this deployment configuration separate from application settings. The TCP client does not set or read back UART settings. Diagnostics distinguish configured endpoint, TCP status, independently verified gateway settings (or unknown), and observed device responses.
- Restrict the gateway to one authorized client. Bind to loopback when colocated; for a remote gateway use a restricted, protected connection or network. Raw TCP has no built-in authentication and must not be exposed as a public control endpoint. No competing application or test session may open the same adapter or independently write to the gateway.

## Use

- Follow the [Raspberry Pi install and configuration instructions](../README.md#set-up-ser2net-on-raspberry-pi). Listener checks are not physical bus acceptance.
- SI01–SI04 and the mock EX01 variant: exercise the production TCP backend against an isolated loopback test server or injected stream. Check endpoint validation, fragmented/coalesced data, concurrent writes, refusal, EOF, timeout, cancellation, and bounded cleanup. Prove the baseline and simulator do not contact the gateway or open a serial port.
- SI05/EX04: verify that the browser shows the same connection status and raw byte observations as the API without creating a second gateway session.
- SI06 and real EX01: with separate authorization, use a configured gateway and read-only rig to send one approved non-moving fixture. Verify gateway/adapter settings independently, compare the complete reply with independent evidence, check required bus timing on the serial side, and record cleanup. A successful TCP connection, loopback echo, or old local-driver result is not a pass. If no approved rig is available, record **not run**.

### Console Verification
Implement `scripts/ser2nettet.py` as a standalone Python console client that opens one raw TCP session to an explicitly supplied `--host` and `--port`. It does open a serial device, configure the UART, or start the broker, application, or a simulator. Use finite, documented connection, write, and shutdown deadlines. Do not automatically reconnect or replay writes.

- **Receive:** Display incoming bytes promptly as hexadecimal `RX` chunks, including while stdin is idle. Flush each output line so it is visible with interactive and piped stdout. Chunk boundaries are arbitrary and are not SDN frame boundaries.
- **Send:** Pressing Enter submits one line of hexadecimal byte pairs, with or without spaces between pairs. Send exactly the decoded bytes in order without appending a newline or translating bytes. An empty line sends nothing. Invalid input, including incomplete pairs, reports an error and sends zero bytes. Show outgoing bytes as `TX` after a successful socket write; this is not evidence of serial transmission or device response.
- **Exit:** Ctrl+C closes the socket and exits within the shutdown deadline. Report peer EOF as a disconnect. Connection and I/O failures must be visible and produce a nonzero process exit; report a write interrupted after it may have started as indeterminate.
- **Live-connection only:** A session connected to a real adapter is always permitted and is the only configuration. There is no simulation client.

Implement the following integration checks by launching the actual console script as a subprocess with piped stdin and stdout. Assert on bytes, not TCP chunk counts. Bound all waits and capture diagnostics and exit status; always close the peer and clean up the process, including on failure.

| Check | Setup and pass criteria |
| --- | --- |
| CV01: Isolated console exchange | Start a test-owned loopback TCP listener on an ephemeral port and pass its endpoint to the console. Send binary chunks while stdin is idle and reconstruct the exact bytes from `RX` output. Submit blank and invalid lines and verify zero bytes on the peer. Submit valid hex including non-printable bytes and verify the peer receives exactly the decoded bytes, with no line ending. Verify `quit` closes the TCP session within the deadline. |
| CV02: Isolated console errors | Use an isolated refused endpoint and a peer that disconnects during an active session. Verify the appropriate diagnostic, nonzero exit on connection failure, and bounded shutdown without a second connection or write replay. Also verify stdin EOF closes an established isolated session. |
| CV03: Real serial exchange (opt-in only) | Use the configured `ser2net` service, its actual RS-485 adapter and an approved stationary SDN device on a read-only rig. First verify adapter settings and exclusive ownership. With the approved profile, confirm a non-allowlisted console line causes no serial TX, then enter the one approved request through stdin. Verify genuine serial TX/RX, reconstruct the complete reply from console `RX` chunks, and compare it with independently approved reply evidence. Check on-wire frame continuity and turnaround, and record cleanup. No echo, simulator, or fallback peer can pass this check. |
|CV04: Device Scan | Scan SDN network for all devices and list all devices found on SDN netwwork |

Keep all tests are live integration tests communicating with ser2net.

## Design

Keep TCP I/O and buffering below SDN; TCP has no frame boundaries and network or gateway buffering can change chunking and timing. Verify the required on-wire spacing and turnaround on the rig rather than inferring them from socket timestamps. The retired local-driver spec, implementation, and tests remain in Git history; their results do not establish gateway conformance.

