# SdnApi service

## Description

The Python class [SdnApi](../curtain_control_app/sdn_api.py) exchanges Somfy SDN requests and reports with the real device network through ser2net. It owns protocol validation, framing, reply matching, and bus scheduling. It does not consume MQTT intents or own desired state, schedules, or protection policy. Simulation and recording are not constructor options or responsibilities of this class.

## Interface

- CurtainController sends private, policy-approved device requests and read queries to SdnApi. SdnApi returns correlated transmission results or typed errors to CurtainController and delivers decoded motor observations and device health. CurtainController owns the [client-facing MQTT boundary](contracts/README.md#mqtt-device-integration-target).
- SdnApi sends encoded SDN frames to the [raw TCP backend for ser2net](Ser2netSpec.md) and receives raw byte chunks from that same connection. MQTT clients never use the byte interface.

### Functional API

These are target signatures on one shared `SdnApi` instance; `self` is omitted. Use fixed, typed parameters, with no arbitrary opcode, untyped DATA, or wildcard arguments. `MotorAddress` and `GroupAddress` are distinct validated 24-bit address types. `ControlTarget` is their union. Device I/O is asynchronous; `capabilities()` is a cached lookup. Each profile defines supported methods, DATA codecs, addressed responses, and legal values. Reject unsupported operations and invalid parameters before writing.

When constructing a private SdnApi address type, accept a string with the `0x` prefix and one to six hexadecimal digits (either digit case), or an integer in `0..0xFFFFFF`. For example, `"0x065F07"` and `417543` identify the same motor. Normalize both forms to the same integer before applying the motor or group type's reserved-address rules and encoding the frame. Reject bare or decimal strings, booleans, floats, and out-of-range values. This does not change the [public configuration and API format](curtain-control-requirements.md#L258): quoted `0x`-prefixed hexadecimal with six uppercase digits.

| Session and control signature | Result or behavior |
| --- | --- |
| `__init__(address: str, port: int)` | Validate the ser2net endpoint without opening a socket. The gateway IP address is distinct from the fixed SdnApi controller source `0x000002`. Bus timing and deadlines are internal, not constructor inputs. |
| `start()` | `None`; open the TCP connection and start one receive task. |
| `close()` | `None`; cancel pending requests and close the TCP connection within the backend deadline. This is not a motor stop. |
| `reconnect()` | `None`; start a new connection generation, mark old observations stale, and do not replay writes. |
| `capabilities(motor: MotorAddress)` | `DeviceCapabilities`; distinguish configured, verified, and unsupported capabilities without probing the bus. |
| `stop(target: ControlTarget)` | `DispatchReceipt`; sends `CTRL_STOP` (`0x02`) with fixed DATA supplied internally. |
| `move(target: ControlTarget, *, move_type: MoveType = MoveType.PERCENT, value: PresetIndex \| PulsePosition \| PositionPercent \| None = None, verified: VerifiedMove \| None = None)` | `DispatchReceipt`; `CTRL_MOVETO` to an absolute destination selected by `move_type`. IP and pulses require verified move evidence. |
| `relative_move(target: ControlTarget, *, move_type: RelativeMoveType = RelativeMoveType.PULSES_DOWN, value: PulseDistance \| MoveDuration \| None = None, verified: VerifiedMove \| None = None)` | `DispatchReceipt`; `CTRL_MOVEOF` with the action and direction selected by `move_type`. All relative moves require verified move evidence. |
| `move_momentary(target: ControlTarget, direction: Direction, duration: MoveDuration, speed: SpeedSelector)` | `DispatchReceipt`; timed directional movement. |
| `cancel_adjustment(target: ControlTarget)` | `DispatchReceipt`; profile-specific adjustment cancellation, not ordinary stop. |
| `wink(motor: MotorAddress)` | `DispatchReceipt`; [`CTRL_WINK` (`0x05`)](#physical-identification-ctrl_wink-0x05) identifies one motor by moving it. |

`DispatchReceipt` reports transmission and, only when implemented and requested, acknowledgment. Neither confirms that motion finished. CurtainController resolves group membership, decides policy, and verifies every motor. Use a native group frame only for a verified group and uniform command; otherwise Controller dispatches individual motor commands. Do not send group queries.

SdnApi does not query motion status or require a cached status before sending an approved `move()`, `relative_move()`, or `wink()` request. Dispatch depends on request validity, device capability, and a usable link, not on a `stopped` report. This does not override device faults or CurtainController safety policy, and a transmission receipt is not proof that the device accepted or executed the command.

#### Absolute and relative moves

For the base non-tilting ST30 profile, both move commands use four logical DATA bytes: `[function, value_low, value_high, 0x00]`. The unsigned 16-bit value is little-endian; the fourth byte is reserved. The [frame builder](#bit-wise-framing-and-javascript-precedence) inverts each DATA byte on the wire. Validate the value against the selected profile and its capabilities before encoding; do not truncate, round, or clamp unsupported values.

The defaults select a move type, not a position, distance, or duration. Omit `value` only for limit and next-IP moves; SdnApi inserts the wire value `0` for those types. Reject a supplied value for those types and a missing or invalid value for all others before sending any bytes.

**Absolute position: `move()` / `CTRL_MOVETO` (`0x03`).** The command selects a destination, not a distance from the current position. `move(target, value=50)` selects 50 percent.

| Function | `MoveType` | Value or behavior |
| --- | --- | --- |
| `0x00` | `DOWN_LIMIT` | Move to the down limit; omit `value`. |
| `0x01` | `UP_LIMIT` | Move to the up limit; omit `value`. |
| `0x02` | `IP` | `PresetIndex`: configured IP slot index, not a pulse count. |
| `0x03` | `PULSES` | `PulsePosition`: absolute pulse count in the device's coordinate system. |
| `0x04` | `PERCENT` (default) | `PositionPercent`: absolute whole percentage, `0` through `100` inclusive. |

**Relative movement: `relative_move()` / `CTRL_MOVEOF` (`0x04`).** The move type includes direction; the value is not a signed offset. `relative_move(target, value=20)` selects 20 pulses down. Timed variants are distinct from `move_momentary()` (`CTRL_MOVE`, `0x01`).

| Function | `RelativeMoveType` | Value or behavior |
| --- | --- | --- |
| `0x00` | `NEXT_IP_DOWN` | Move to the next configured IP down; omit `value`. |
| `0x01` | `NEXT_IP_UP` | Move to the next configured IP up; omit `value`. |
| `0x02` | `PULSES_DOWN` (default) | `PulseDistance`: positive pulse distance down. |
| `0x03` | `PULSES_UP` | `PulseDistance`: positive pulse distance up. |
| `0x04` | `TIMED_DOWN` | `MoveDuration`: positive duration in 10 ms units, down. |
| `0x05` | `TIMED_UP` | `MoveDuration`: positive duration in 10 ms units, up. |

These tables document the base function codes; they do not enable new hardware behavior. The [Milestone 2 compatibility matrix](curtain-control-requirements.md#sdn-document-and-javascript-compatibility-matrix) still governs which functions are enabled. Absolute IP and pulse moves and all relative functions require profile-specific verification before use; newer tilt functions are outside this base profile.

For the base ST30 encoder, IP indices are `1..16`, absolute pulses fit in `0..65535`, and relative pulse distances and timed values fit in `1..65535`. These are encoding bounds, not safe travel or duration limits. The codec supports all eleven function payloads for isolated verification; the runtime gates below still apply.

**Current implementation.** `move()` and `relative_move()` dispatch all base modes to a single ST30 motor (`int` or `0x` address). For absolute IP/pulses and all relative modes, the caller must supply `VerifiedMove(motor, move_type, value)` only after independently confirming device support and safe travel for that exact request. The motor is the normalized integer address; omit the value for next-IP modes. Missing or mismatched evidence raises `SdnValidationError` before writing. The evidence record is not a hardware check and does not confirm movement. The four existing limit/percentage/stop paths do not require it. Receipts report transmission only. Native group writes remain on the existing Controller `send()` interface; do not pass a group ID as a motor address.

#### Physical identification: `CTRL_WINK` (`0x05`)

Sonesse 30 RS485 profile section 4.4.3.5 defines `CTRL_WINK` as a physical motor identification command. `wink(motor)` addresses one motor, not a group or broadcast, and sends an empty DATA field (11 total frame bytes). It is not a read-only probe.

With ACK clear, no immediate reply is expected. An ACK, if requested and supported by the profile, does not verify that the motor moved. A subsequent status report may identify wink as the cause. The encoder is implemented and checked over loopback; the [Milestone 2 hardware acceptance](curtain-control-requirements.md#sdn-protocol) remains pending. Call `wink()` only for a verified ST30 motor on a separately approved motion rig.

#### Read queries

| Read signature | Result |
| --- | --- |
| `get_position(motor: MotorAddress, timeout: ReplyTimeout)` | `PositionReport`; pulses, position percentage and supported preset/tilt fields. |
| `get_status(motor: MotorAddress, timeout: ReplyTimeout)` | `StatusReport`; motion status, direction, command source, and cause. |
| `get_limits(motor: MotorAddress, timeout: ReplyTimeout)` | `LimitsReport`. |
| `get_direction(motor: MotorAddress, timeout: ReplyTimeout)` | `RotationDirection`. |
| `get_rolling_speed(motor: MotorAddress, timeout: ReplyTimeout)` | `RollingSpeedReport`. |
| `get_tilting_speed(motor: MotorAddress, timeout: ReplyTimeout)` | `TiltingSpeedReport`, only for a verified tilting profile. |
| `get_preset(motor: MotorAddress, index: PresetIndex, timeout: ReplyTimeout)` | `PresetReport`; includes whether the slot is configured. |
| `get_dct_lock(motor: MotorAddress, input_id: DctInput, timeout: ReplyTimeout)` | `DctLockReport`; input lock state, not a button press. |
| `get_network_lock(motor: MotorAddress, timeout: ReplyTimeout)` | `NetworkLockReport`. |
| `get_app_mode(motor: MotorAddress, timeout: ReplyTimeout)` | `AppModeReport`, where supported. |
| `get_factory_default_status(motor: MotorAddress, setting: FactorySetting, timeout: ReplyTimeout)` | `FactoryDefaultReport`; this read changes nothing. |
| `get_node_address(motor: MotorAddress, timeout: ReplyTimeout)` | `NodeAddressReport`; addressed read only. |
| `get_label(motor: MotorAddress, timeout: ReplyTimeout)` | `NodeLabel`. |
| `get_serial_number(motor: MotorAddress, timeout: ReplyTimeout)` | `DeviceSerialNumber`. |
| `get_stack_version(motor: MotorAddress, timeout: ReplyTimeout)` | `StackVersion`. |
| `get_app_version(motor: MotorAddress, timeout: ReplyTimeout)` | `AppVersion`. |
| `get_group_slot(motor: MotorAddress, slot: GroupSlot, timeout: ReplyTimeout)` | `GroupSlotReport`; motor-programmed membership, separate from application inventory. |
| `get_network_stats(motor: MotorAddress, timeout: ReplyTimeout)` | `NetworkStatsReport`. |
| `get_network_error_stats(motor: MotorAddress, timeout: ReplyTimeout)` | `NetworkErrorStatsReport`. |

`ReplyTimeout` is positive and finite. Register a waiter before writing; allow at most one outstanding query per bus. Match a valid report by expected command, source motor, selector when available, and current connection generation. The destination address is metadata, not a matching criterion; it need not equal the controller's transmit source address. On timeout, quiesce before repeating an indistinguishable query. A late or unmatched report may update observations but must not complete an obsolete request. Report validation, transport, NACK (where supported), and timeout errors distinctly. Routine operation starts with open, close, stop, percentage, position, and status under the governing milestone.

#### Commissioning and service operations

The proposed `SET` methods below are disabled until the command profile, authorization, and independent wire fixtures are approved. They return `ConfigurationReceipt`, distinguishing a write, an acknowledgment when supported, and verified readback where available. The API must not turn an acknowledged write into a claim of verified state.

| Fixed signature | Verification or scope |
| --- | --- |
| `set_limit(motor: MotorAddress, change: LimitChange, auth: MaintenanceAuthorization)` | `get_limits`. |
| `set_direction(motor: MotorAddress, direction: RotationDirection, auth: MaintenanceAuthorization)` | `get_direction`. |
| `set_rolling_speed(motor: MotorAddress, speeds: RollingSpeeds, auth: MaintenanceAuthorization)` | `get_rolling_speed`. |
| `set_tilting_speed(motor: MotorAddress, speeds: TiltingSpeeds, auth: MaintenanceAuthorization)` | `get_tilting_speed` on a verified tilting profile. |
| `set_preset(motor: MotorAddress, index: PresetIndex, position: PulsePosition, auth: MaintenanceAuthorization)` | Read the same preset index. |
| `delete_preset(motor: MotorAddress, index: PresetIndex, auth: MaintenanceAuthorization)` | Verify the same index is unset. |
| `set_dct_lock(motor: MotorAddress, change: DctLockChange, auth: MaintenanceAuthorization)` | Verify the addressed input lock with `get_dct_lock`. |
| `set_network_lock(motor: MotorAddress, change: NetworkLockChange, auth: MaintenanceAuthorization)` | Verify with `get_network_lock`. |
| `set_app_mode(motor: MotorAddress, mode: AppMode, auth: MaintenanceAuthorization)` | Profile-gated; verify with `get_app_mode`. |
| `set_label(motor: MotorAddress, label: NodeLabel, auth: MaintenanceAuthorization)` | `get_label`. |
| `set_group_slot(motor: MotorAddress, slot: GroupSlot, group: GroupAddress, auth: MaintenanceAuthorization)` | Read the same slot back; changing application membership does not call this method. |
| `clear_group_slot(motor: MotorAddress, slot: GroupSlot, auth: MaintenanceAuthorization)` | Verify the same slot is empty; require documented clear semantics. |
| `set_network_stats(motor: MotorAddress, change: NetworkStatsChange, auth: MaintenanceAuthorization)` | Disabled pending the referenced stack specification and fixtures. |
| `discover_nodes(plan: DiscoveryPlan, auth: MaintenanceAuthorization)` | `DiscoveryReport`; isolated service procedure, not a routine group or broadcast query. |
| `restore_factory_settings(motor: MotorAddress, selection: FactoryResetSelection, auth: MaintenanceAuthorization)` | `ResetReceipt`; separate commissioning procedure, excluded from normal Controller actions. |

The Sonesse profile's command catalog is not proof of device support. Keep ILTv2 compatibility and vendor-internal `PROC` messages in separate, disabled-by-default profiles. The [command compatibility matrix](curtain-control-requirements.md#sdn-document-and-javascript-compatibility-matrix) records unresolved legacy IDs and must be consulted before enabling any extension.

#### Reading keypad and other bus messages

Receive methods consume events from the same receive task used for query replies. They do not issue a request or read the backend independently. Stream iterators release their subscriptions when closed. One-shot subscribers shall close their handles explicitly. A subscription's capacity is positive and bounded; overflow or reconnect reports a `StreamGap` instead of silently implying continuous observation.

The receive task processes structurally valid SDN frames from ser2net without filtering by destination address. Validate framing, length, and checksum before interpreting a message. Decode supported messages whether solicited or unsolicited, and expose structurally valid but unsupported messages as raw frame events without inferring device state. For a node type whose address encoding is unknown, retain the raw bytes and leave the decoded addresses unset. Subscription selection limits what an individual consumer receives, not what the receive task processes. Passively observed traffic never triggers retransmission.

| Fixed signature | Result |
| --- | --- |
| `keypad_events(keypad: KeypadAddress, capacity: QueueCapacity)` | `AsyncIterator[KeypadStreamItem]`; known keypad commands and verified button transitions only. |
| `motor_activity_events(motor: MotorAddress, capacity: QueueCapacity)` | `AsyncIterator[MotorActivityStreamItem]`; decoded position, status, and local-input observations. |
| `bus_events(selection: BusEventSelection, capacity: QueueCapacity)` | `AsyncIterator[BusStreamItem]`; selected events in receive order for correlation across devices. |
| `subscribe_messages(selection: BusEventSelection, capacity: QueueCapacity)` | `BusEventSubscription`; create a bounded cursor for one-shot reads without starting another receiver. |
| `read_next_event(subscription: BusEventSubscription, timeout: ReplyTimeout)` | `BusStreamItem`; a typed timeout means no matching event was observed. |
| `close_subscription(subscription: BusEventSubscription)` | `None`; release only the consumer's cursor, not the bus connection. |

```python
KeypadStreamItem = ButtonTransitionObserved | KeypadCommandObserved | StreamGap
MotorActivityStreamItem = LocalMotorActivityObserved | MotorReportObserved | StreamGap
BusStreamItem = SdnBusEvent | StreamGap
```

Every event carries receipt time and monotonic time, connection generation, frame sequence, and source address when known. A matched reply and its published observation share the same frame identity. `BusEventSelection` selects named categories such as keypad commands, motor reports, unmatched replies, unknown validated frames, and link health; it is not an arbitrary payload filter.

| Event | Required evidence |
| --- | --- |
| `ButtonTransitionObserved` | Verified keypad protocol or independent captures identify the button and actual press, release, or hold transition. |
| `KeypadCommandObserved` | A known keypad emitted a validated command. Record the action and motor/group target when decoded; this does not imply a specific physical button transition. |
| `LocalMotorActivityObserved` | Fresh motor feedback establishes local-input activity. A repeated DCT source flag or `GET_DCT_LOCK` report does not establish a new press. |
| `MotorReportObserved` | Valid motor DATA; distinguish a matched reply from an unmatched observation. Preserve unknown source rather than inferring a keypad. |
| `StreamGap` | Observation continuity is broken. Rebuild state through fresh reports; do not infer missed button events. |

Do not retransmit an observed keypad command already on the bus. DCT-connected buttons may leave only motor status evidence; exact transitions then require a separate verified input source. Use approved passive captures for the [installed switches](../curtains.yaml#L207) before promising button-level events. `POST`, `ACK`, and `NACK` are decoded by the receive path; the production Controller does not emit them through a public `post()` method.

### Bit-wise framing and JavaScript precedence

Use the [Sonesse 30 RS485 profile](../Documents/sonesse-30-rs485_profile.pdf) for device command/DATA definitions and the [system SDN protocol contract](curtain-control-requirements.md#sdn-protocol) for the common header. Where the sources conflict, the byte sequence produced by [JavaScript `SomfyMsg`](../sdn-protocol.js#L176) is authoritative for the legacy compatibility profile. Do not use the legacy receive parser as a format reference. Conflicting command names or IDs without a verified encoder/capture remain disabled rather than inferring a wire action from the name alone.

The legacy JavaScript controller uses [`srcAddr = 0x01`](../sdn-protocol.js#L42). SdnApi instead uses the fixed 24-bit source `0x000002`, transmitted as `00 00 02`, to avoid the Basement switch's address. The address must be unused by any other device on the test bus. This is not the ser2net IP address. Native group control uses the group ID in the source field instead.

The UART runs at 4800 baud, half-duplex: one start bit (`0`), eight data bits sent bit 0 first, odd parity, and one stop bit (`1`). UART bit order is separate from the order of bytes in multi-byte fields. A message has no delimiter byte: use the validated length, checksum, and idle/timing requirements. Let `L` be total frame bytes including the checksum and `D` be DATA bytes: `L = 11 + D`, `0 <= D <= 21` in the current contract.

| Zero-based byte offset | Logical bits and fields | JavaScript-compatible wire bytes |
| --- | --- | --- |
| `0` | Bits `7:0`: command (`MSG`). | `NOT8(MSG)`. |
| `1` | Bit `7`: ACK requested; bit `6`: reserved EXT; bits `5:0`: total `L`. These are logical bits before inversion. | `NOT8(L)` for current writes. The JavaScript encoder sets neither flag. For receive validation after inversion use masks `0x80`, `0x40`, and `0x3F` respectively. |
| `2` | Bits `7:4`: source node type; bits `3:0`: destination node type. Master-to-ST30 logical value is `0x02`. | The JavaScript encoder fixes the logical request value to `0x02`, giving wire `0xFD`. Decode device replies separately. |
| `3..5` | 24-bit source node address, or group ID for native group control. | Requests: most-significant byte first, **not inverted**. Captured ST30 replies: motor source least-significant byte first, with each byte inverted. |
| `6..8` | 24-bit destination. Native group control requests use logical destination `0x000000`. | Requests: apply `NOT8` to destination bytes in least-significant-byte-first order (`FF FF FF` for a group command, not a broadcast). Captured ST30 replies: controller destination most-significant byte first, **not inverted**. |
| `9..L-3` | `D` command-specific DATA bytes; absent when `L = 11`. Numeric DATA order is defined by the command. | `NOT8` each DATA byte in order. For example, non-tilting legacy `CTRL_MOVETO` DATA is `[function, value_low, value_high, 0x00]` before inversion. |
| `L-2`, `L-1` | 16-bit additive checksum. | Sum the actual transmitted bytes at offsets `0..L-3` modulo `65536`, including the unchanged source bytes. Append bits `15:8` then `7:0`, without inversion. |

`NOT8(x) = x XOR 0xFF` for an unsigned byte. Example fixture: a no-DATA `GET_MOTOR_POSITION` (`0x0C`), source `0x0000A5`, destination `0x065F07`, produces `F3 F4 FD 00 00 A5 F8 A0 F9 06 1A`. This is an offline wire-format example, not authorization to transmit. A strict documented encoding, if later needed, requires a separately selected and verified profile; do not silently switch framing or retry with a different encoding.

#### SomfyMsg Format

SdnApi shall implement `somfy_msg(src_addr, dest_addr, cmd, msg_data) -> bytes` as the single outbound SDN frame encoder. Every supported outbound SDN command, including queries, movement, stop, and wink, shall pass its logical source address, destination address, opcode, and command-specific DATA to this function. Command helpers may validate and assemble logical DATA, but must not build headers, invert bytes, compute checksums, or construct complete frames independently. The TCP backend sends the returned immutable bytes unchanged. Any compatibility entry point must delegate to the same encoder rather than duplicate it.

The production encoder, [`SdnApi.somfy_msg()`](../curtain_control_app/sdn_api.py), validates addresses, the supported opcode, and the DATA type and length before building the frame. It opens no connection and does not decode replies. The existing `sdn_msg()` and `SdnApi.SdnMsg()` entry points delegate to it. The reference below illustrates framing after validation; it is not a second production encoder.

```python
CONTROLLER_ADDRESS = 0x02
ST30 = 0x02

def somfy_msg(src_addr: int, dest_addr: int, cmd: int, msg_data: bytes) -> bytes:
    frame = bytearray(11 + len(msg_data))
    frame[0] = cmd ^ 0xFF
    frame[1] = len(frame) ^ 0xFF
    frame[2] = ST30 ^ 0xFF
    frame[3:6] = src_addr.to_bytes(3, "big")
    frame[6:9] = bytes(byte ^ 0xFF for byte in dest_addr.to_bytes(3, "little"))
    frame[9:-2] = bytes(byte ^ 0xFF for byte in msg_data)
    checksum = sum(frame[:-2]) & 0xFFFF
    frame[-2:] = checksum.to_bytes(2, "big")
    return bytes(frame)


request = somfy_msg(CONTROLLER_ADDRESS, 0x06796E, 0x0C, b"")
assert request == bytes.fromhex("F3 F4 FD 00 00 02 91 86 F9 04 F6")
```

## Use

CurtainController calls SdnApi directly to send approved device commands and consume feedback for operation verification. Validate the private device path with isolated fixtures and retain the protocol and hardware checks under the existing milestones.

```python
from curtain_control_app.sdn_api import SdnApi

sdn = SdnApi(gateway_host, gateway_port)
```

The [SDN command-line script](../scripts/sdn_api.py) reads position, reads status, wink, and moves motor. 

The [read-only example](../examples/sdn_read_only.py) queries position and status for [Sunroom SE1](../curtains.yaml#L72), address `0x067944`:

```text
python -m examples.sdn_read_only --host 192.168.1.89 --port 2000 --confirm-read-only-rig --confirm-legacy-source-unused
```

The example sends no movement or configuration command. A successful JSON response does not replace the independent capture, timing, and approval required by the [Milestone 2 checks](curtain-control-requirements.md#milestone-2-sdnapi).

### Live integration test

The [hardware tests](../tests/test_sdn_queries.py) use only a live ser2net server and default to `192.168.1.89:2000`. They skip unless explicitly enabled. Before enabling them, confirm exclusive gateway access, verify the serial settings, and approve the endpoint and selected motors. `CURTAINCONTROL_SDN_HOST` and `CURTAINCONTROL_SDN_PORT` override the endpoint. The separate read-only smoke test defaults to [Sunroom SE3](../curtains.yaml#L90) (`0x06796E`); `CURTAINCONTROL_SDN_MOTOR` changes only that smoke test, not the fixed Sunroom cases below.

From PowerShell, only if the fixed source `0x000002` is verified unused on that bus. `CURTAINCONTROL_SDN_CONTROLLER` confirms the fixed address; it does not override it:

```powershell
$env:CURTAINCONTROL_SDN_CONTROLLER = '0x000002'
$env:CURTAINCONTROL_LIVE_SDN = '1'
try {
	python -m pytest tests/test_sdn_queries.py -m 'hardware and not motion' -k sunroom -v -s
} finally {
	Remove-Item Env:CURTAINCONTROL_LIVE_SDN, Env:CURTAINCONTROL_SDN_CONTROLLER
}
```

Once enabled, a connection or query failure fails the test; it never falls back to a fake. The default reply timeout is 2 seconds per query, measured after the write; `CURTAINCONTROL_SDN_REPLY_TIMEOUT` can override it with positive finite seconds based on the approved rig's timings. The smoke test's reported call durations also include bus pacing. The [isolated protocol tests](../tests/test_sdn_protocol.py) cover framing, matching, and timeout recovery without a device; they do not substitute for independent on-wire evidence.

<a id="planned-sunroom-live-integration-cases"></a>

#### Sunroom live integration cases

Use [Sunroom SE1](../curtains.yaml#L72) (`0x067944`) and [Sunroom SE2](../curtains.yaml#L189) (`0x067D0E`). All cases require the gateway, UART, exclusivity, and source-address checks. Motion scenarios are approved for implementation; executing them requires an explicit rig opt-in. The default travel verification deadline is five seconds per leg, including dispatch and feedback.

| Case | Motor SDN address | Procedure and pass condition |
| --- | --- | --- |
| 1 | `0x067944` | Read status; verify a valid, fresh reply from the listed address with decoded motor status. |
| 2 | `0x067D0E` | Read status; verify a valid, fresh reply from the listed address with decoded motor status. |
| 3 | `0x067944` | Read position; verify a valid, fresh reply from the listed address with a percentage in `0..100`. |
| 4 | `0x067D0E` | Read position; verify a valid, fresh reply from the listed address with a percentage in `0..100`. |
| 5 | `0x067944` | Send one addressed `CTRL_WINK`; independently observe identification movement by the motor at the listed address. |
| 6 | `0x067D0E` | Send one addressed `CTRL_WINK`; independently observe identification movement by the motor at the listed address. |
| 7 | `0x067944` | Read and save the initial pulse count, move to the approved absolute pulse target, verify landing, restore the saved pulse count, and verify the final landing. Use the listed address throughout. |
| 8 | `0x067D0E` | Repeat case 7 using `0x067D0E` throughout. Never use one motor's initial position to restore another motor. |

Run one approved motor at a time with `-m 'hardware and motion'`. Set `CURTAINCONTROL_SDN_MOTION_MOTOR` to its exact address. For move-and-restore, set `CURTAINCONTROL_SDN_PULSE_MIN` and `CURTAINCONTROL_SDN_PULSE_MAX` to the verified pulse envelope and `CURTAINCONTROL_SDN_TARGET_PULSES` to an integer strictly inside it. The test also covers `0x06796E` using that motor's own approved inputs. Set `CURTAINCONTROL_SDN_TRAVEL_TIMEOUT` to a positive finite per-leg deadline based on the actual travel distance if the five-second default is too short. Wink uses the separate percentage envelope (`CURTAINCONTROL_SDN_SAFE_MIN`, `CURTAINCONTROL_SDN_SAFE_MAX`, and `CURTAINCONTROL_SDN_POSITION_TOLERANCE`) and requires `CURTAINCONTROL_SDN_WINK_VERIFIED=1` and an interactive observer (`-s`).

For cases 5 through 8, do not poll motion status or wait for `stopped` before requesting an otherwise approved command. This removes the status check, not the rig preflight: verify that travel is unobstructed, resolve any known fault or lockout before live motion, and do not override device protections. The existing hardware tests still check for `stopped` before dispatch; this specification change does not alter the executable tests.

For pulse move-and-restore, the landing tolerance is the larger of 10 pulses or 2% of the configured pulse span, rounded down to whole pulses. Skip if the initial position is within tolerance of the target or exactly at either configured bound: the former cannot demonstrate the move, and the latter cannot be restored with an interior pulse target. After each move, require fresh addressed pulse feedback and `stopped` status within the approved deadline. Report a timeout, fault, or uncertain transmission explicitly. Do not send a blind restore command after a fault or loss of feedback; report the last verified position and leave recovery to the operator.

#### Live acceptance for each move type

For each approved case on `0x067944` and `0x067D0E`, record fresh initial position feedback (percentage, pulses and preset index when applicable). Compute the expected destination or approved endpoint range before dispatch. Send one command, then verify fresh final position and `stopped` status from the same motor within the approved deadline. Require an observable displacement in the intended direction and agreement within ±5 percentage points of the expected percentage; use the approved pulse tolerance and preset identity checks where applicable. Do not count an already-at-target position, a receipt, or an arbitrary displacement as a pass.

| Move type | Expected final feedback |
| --- | --- |
| `DOWN_LIMIT`, `UP_LIMIT` | The respective commissioned limit, starting away from it. |
| `IP` | The selected programmed preset index and position. |
| `PULSES` | The requested absolute pulse position. |
| `PERCENT` | The requested absolute percentage. |
| `NEXT_IP_DOWN`, `NEXT_IP_UP` | The next programmed preset in the selected direction, starting where such a preset is known to exist. |
| `PULSES_DOWN`, `PULSES_UP` | The initial pulse position offset by the requested distance in the selected direction, using the motor's verified coordinate convention. |
| `TIMED_DOWN`, `TIMED_UP` | Displacement in the selected direction and a final position in the profile's pre-established acceptance range for the chosen duration. |

Do not run a case without verified limits, bounds and expected feedback for that motor and move type. Mark it not run until those inputs are available. Existing hardware cases do not yet execute this extended matrix.

## Design

Keep the Controller's MQTT adapter separate from SDN framing, transaction scheduling, and byte transport. Run one active SdnApi instance per bus, with one TCP receive owner and serialized bus transactions. Report transport health and decoded feedback separately from command results so a successful write is not mistaken for movement. Simulation and persistent recording require separate integration outside this real gateway class; later-milestone requirements that describe injecting them into SdnApi need reconciliation before those milestones are implemented.
