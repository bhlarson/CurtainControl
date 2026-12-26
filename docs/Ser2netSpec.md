# ser2net gateway and TCP byte backend

**Status:** Target for [Milestone 1](curtain-control-requirements.md#milestone-1-serialrs485-interface--web-server--web-client); not implemented or verified by this specification change.

## Description

`ser2net` replaces direct Python ownership of the physical serial device. Run it next to the USB-to-RS485 adapter, which it opens and configures. Milestone 1 diagnostics exercise the asynchronous TCP byte backend directly. In the [MQTT target architecture](curtain-control-requirements.md#target-architecture), [SdnApi](SdnApiSpec.md) is the sole authorized gateway client through that backend; CurtainController and other clients use MQTT. `ser2net` does not handle MQTT, SDN frames, or device state. `SdnSim` replaces the TCP backend in simulation and needs neither a gateway nor an OS serial port.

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

## Design

Keep TCP I/O and buffering below SDN; TCP has no frame boundaries and network or gateway buffering can change chunking and timing. Verify the required on-wire spacing and turnaround on the rig rather than inferring them from socket timestamps. The retired local-driver spec, implementation, and tests remain in Git history; their results do not establish gateway conformance.
