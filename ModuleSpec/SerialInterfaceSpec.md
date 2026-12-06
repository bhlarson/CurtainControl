<a id="module-specification"></a>

# SerialInterface
- Original specification date: 2026-11-01.
- Scope and assignment: [Milestone 1](../docs/curtain-control-requirements.md#milestone-1-serialrs485-interface--web-server--web-client), [M1-serial-interface](../docs/work/m1-serial-interface.md) (Brad Larson).
- Review status: this revision is pending review. SI01-SI04 are implemented and pass through the production transport. The SI06 harness is implemented and opt-in; no approved rig was available to run it. Verification status is recorded under [Acceptance checks](#acceptance-checks).
- Implementation module: [serial_interface.py](../curtain_control_app/serial_interface.py).

## Description

`SerialInterface` is an independently usable asynchronous RS-485 byte transport. It receives validated settings and an optional synchronous driver factory, opens one configured adapter, reads arbitrary byte chunks, serializes complete writes, and closes the driver.

It does not load configuration or credentials, parse SDN messages, resolve motor/group addresses, verify movement, retry commands, or implement controller policy, HTTP, scheduling, or simulation. A successful write means transmission to the driver, not motor movement or completion.

## Interface

### Settings and connection

The caller supplies validated serial settings; configuration-file access remains in the application's configuration boundary. Construction performs no device access and starts no tasks.


| Setting | Required default or behavior |
|---|---|
| Port | Explicit configured adapter; connect to configured port, for example `/dev/ttyUSB0` on Raspberry Pi. No scanning or fallback to another port. |
| Baud rate | 4800. |
| Data bits | 8. |
| Parity | Odd. |
| Stop bits | 1. |
| Flow control | Software, RTS/CTS, and DSR/DTR flow control disabled. |
| Timeouts | Finite driver read and write timeouts; no indefinitely blocking driver call. |
| Direction | Use an adapter with automatic half-duplex direction handling, or explicitly configure the required direction mechanism before accepting the rig. |

Use an isolated two-wire USB-to-RS485 adapter wired according to the adapter and installed-motor documentation, including signal ground where required. UART handles least-significant-bit-first transmission; do not reverse bits in software. Verify effective driver settings against requested settings. A mismatch fails opening and releases any partially initialized handle.

### Byte I/O and Lifecycle

1. Open only on `await open()`. Repeated open while already open does not create a second handle.
2. `read()` returns a nonempty immutable byte chunk, unchanged. Driver timeouts with no data do not fabricate a frame or a device failure; continue waiting until bytes, cancellation, close, or a driver failure. A read can contain part of a frame or several frames.
3. `write(data)` supplies the complete byte sequence to one ordered driver write. Serialize concurrent writes without interleaving their bytes; report short or failed writes as typed transport errors. Never silently truncate, resend, or split the caller's sequence into protocol packets.
4. Run blocking driver operations outside the event loop. A waiting read or write must not prevent other asynchronous application work.
5. `close()` releases the handle, rejects subsequent I/O until reopened, and is harmless when repeated. Pending I/O must complete or terminate within documented finite driver limits. A read interrupted by close raises the typed closed/transport error rather than reporting an empty successful response.
6. Cancelling a coroutine does not prove a driver write was physically prevented. If transmission may have begun, its outcome is indeterminate; callers must not infer motor state or blindly replay it. Cleanup must still release the driver. Test close/cancellation races explicitly.
7. Open/read/write failures raise `SdnTransportError` or the shared typed transport-error equivalent. Error messages must not expose credentials or unnecessarily reveal internal exception details. Cleanup failure must be observable in acceptance evidence, not reported as successful cleanup.

SDN bus-idle detection, the conservative minimum 100 ms between master requests, reply matching, query serialization, and incomplete-frame handling belong to `SdnApi`. The transport's write lock prevents interleaving but does not establish bus-idle compliance. A complete driver write is necessary but does not by itself prove the physical inter-character gap is below 1 ms; real-driver/line evidence is required. Milestone 1 diagnostic callers must respect the same installation timing constraints.

### Public contract

The examples use the `transport`, `settings`, and fake-driver fixture from the embedded program below. They describe required behavior; the Validation section states the evidence still required.

| Public member | Inputs and result | Errors and lifecycle | Example | Verification |
|---|---|---|---|---|
| `SerialInterface(settings, serial_factory=None)` | Validated port/serial settings and optional driver factory; returns an unopened instance. | No driver, file, provider, or task access during construction. | `transport = SerialInterface(settings, serial_factory=factory)` | SI01; EX01-F01. |
| `is_open` | Read-only Boolean connection indicator. | An open driver is not proof that a motor is reachable. | `assert not transport.is_open` before open; `assert transport.is_open` after open. | SI01/SI04; EX01-F01. |
| `effective_settings` | Read-only snapshot of the settings reported by the current adapter and verified during `open()`. Reading it does not perform driver I/O. | `None` before successful open, after a failed open, and after close; never return stale settings from a previous connection. | After `open()`, inspect the snapshot; after `close()`, assert it is `None`. | SI01/SI04/SI06. |
| `await open() -> None` | Opens the configured driver with validated settings. | Typed transport error on driver initialization or effective-setting mismatch; no leaked handle. | `await transport.open()` | SI01/SI04; EX01-F01 and EX01-F03. |
| `await read() -> bytes` | Returns the next nonempty raw chunk without protocol interpretation. | Typed error for closed/disconnected driver; cancellation propagates. | `first = await asyncio.wait_for(transport.read(), timeout=1.0)` | SI03/SI04; EX01-F01/F04. |
| `await write(data: bytes) -> None` | Writes one complete supplied sequence; no movement-result object. | Typed error on closed port, short write, driver failure, or timeout; no automatic resend. | `await transport.write(b"\x12\x34")` on the fake only. | SI02/SI04; EX01-F01/F02. |
| `await close() -> None` | Closes/releases the adapter and terminates pending work as specified above. | Repeated close is harmless; cleanup outcome must be recorded. | `finally: await transport.close()` | SI04/SI06; every example. |

An injected driver factory accepts pyserial-style keyword arguments (`port`, `baudrate`, `bytesize`, `parity`, `stopbits`, `timeout`, `write_timeout`, `xonxoff`, `rtscts`, `dsrdtr`). The returned driver supports synchronous `read(size)`, `write(data)` returning the byte count, and `close()`, plus the effective-settings attributes needed for verification. If used by the wrapper, `in_waiting` and `flush()` must also be supported by the fake. A byte-backend fake or Milestone 4 `SdnSim` can implement the async transport contract without being a synchronous driver factory.

`effective_settings` returns `EffectiveSerialSettings(port, baudrate, bytesize, parity, stopbits)`, both importable from `curtain_control_app.serial_interface`, alongside `SdnTransportError`.

The [shared-contract register](../docs/contracts/README.md) identifies the byte-backend boundary. The standalone backend-neutral contract and canonical transport error type are deliverables of [M1-serial-interface](../docs/work/m1-serial-interface.md); adapter settings and `effective_settings` are specific to SerialInterface.

## Use

### Embedded Program: Deterministic Construction and Use

**EX01-F01**, mapped to SI01-SI04. This complete example uses the production wrapper with an injected fake driver. The bytes are arbitrary fake-only test data, not approved SDN hardware fixtures. Expected result: two exact RX chunks, one whole TX sequence, closed driver, and an unchanged settings object.

```python
import asyncio

from curtain_control_app.config import SerialConfig
from curtain_control_app.serial_interface import SerialInterface


class ExampleDriver:
	def __init__(self, **options):
		self.options = options
		for name, value in options.items():
			setattr(self, name, value)
		self.in_waiting = 0
		self.chunks = [b"\xAB", b"\xCD\xEF"]
		self.writes = []
		self.closed = False

	def read(self, size):
		return self.chunks.pop(0) if self.chunks else b""

	def write(self, data):
		self.writes.append(bytes(data))
		return len(data)

	def flush(self):
		pass

	def close(self):
		self.closed = True


async def example():
	drivers = []

	def factory(**options):
		driver = ExampleDriver(**options)
		drivers.append(driver)
		return driver

	settings = SerialConfig(
		port="FAKE", baudrate=4800, bytesize=8, parity="odd", stopbits=1,
	)
	transport = SerialInterface(settings, serial_factory=factory)
	assert not transport.is_open and not drivers
	try:
		await transport.open()
		assert transport.is_open
		await transport.write(b"\x12\x34")
		first = await asyncio.wait_for(transport.read(), timeout=1.0)
		second = await asyncio.wait_for(transport.read(), timeout=1.0)
		assert (first, second) == (b"\xAB", b"\xCD\xEF")
		assert drivers[0].writes == [b"\x12\x34"]
		assert drivers[0].options["parity"] == "O"
		assert drivers[0].options["baudrate"] == 4800
	finally:
		await transport.close()
	await transport.close()
	assert drivers[0].closed and not transport.is_open
	print("EX01-F01: fake driver exchange and cleanup passed")


if __name__ == "__main__":
	asyncio.run(example())
```

### Additional Common and Failure Examples

**EX01-F02: short write and concurrent writes (SI02/SI04).** Reuse the embedded fake with a short-writing subclass. The driver may already have sent a prefix; the wrapper must raise rather than claim success or automatically retry.

```python
from curtain_control_app.serial_interface import SdnTransportError


class ShortWriteDriver(ExampleDriver):
	def write(self, data):
		self.writes.append(bytes(data))
		return len(data) - 1


async def short_write_example(settings):
	transport = SerialInterface(settings, serial_factory=ShortWriteDriver)
	try:
		await transport.open()
		try:
			await transport.write(b"\x12\x34")
		except SdnTransportError:
			return "short write reported; physical outcome not inferred"
		raise AssertionError("a short write must not be reported as success")
	finally:
		await transport.close()
```

For ordinary concurrent transmission, integration tests submit distinct sequences through `asyncio.gather(transport.write(first), transport.write(second))` to an instrumented fake. Assert exactly one complete driver write per call, no overlapping writes, and each sequence exactly once. Do not assume arbitrary task scheduling establishes application-level command priority.

**EX01-F03: failed open (SI01/SI04).** Inject a factory raising `OSError`. `await transport.open()` must raise the typed transport error, `is_open` must remain false, repeated close must be harmless, and no later read/write may silently open another adapter.

**EX01-F04: pending read and disconnect (SI03/SI04).** Use a finite-timeout blocking fake instead of the immediate example fake. Start a read task while an independent heartbeat runs, then close or disconnect the driver. Assert responsiveness, a bounded closed/transport failure, no fabricated RX chunk, and released resources. Test cancellation separately; it is not a successful read or proof that an in-flight write was never sent.

### Hardware Example: EX01 / SI06

The real variant substitutes the production pyserial driver, explicit `4800/8/odd/1` settings, and an independently captured, approved non-moving request. It must not transmit the fake-only bytes above.

The rig harness validates the configured adapter, device/profile allowlist, exclusive test-session access, allowed fixture, and bounded deadline before calling the following public-interface pattern. Hardware use is opt-in and never falls back to the fake.

```python
async def approved_read_only_exchange(settings, approved_request, timeout_seconds):
	transport = SerialInterface(settings)
	try:
		await transport.open()
		await transport.write(approved_request)
		chunk = await asyncio.wait_for(transport.read(), timeout=timeout_seconds)
		return chunk
	finally:
		await transport.close()
```

That pattern shows one raw read, not a full packet decoder. The SI06 harness records every delivered chunk needed by the independent fixture, including fragmentation/coalescing, UTC receipt times, monotonic elapsed times, effective serial settings, rig identity, outcome, and cleanup. A timeout or incomplete fixture is not a pass. Read-only teardown closes the port and sends no movement or stop command. S10/H02 later reuse this transport through `SdnApi`; they do not replace SI06 evidence.

### Acceptance checks

Each case shall use Arrange/Act/Assert and record initial state, action, observed output, forbidden side effects, final state, and cleanup. Preserve raw bytes as the oracle; do not use the production decoder to fabricate expected serial traffic.

| ID / example | Initial state and action | Required result and final state | Evidence |
|---|---|---|---|
| SI01 / EX01-F01/F03 | Unopened wrapper; construct, open, inspect configured/effective settings, inject mismatch/open failure. | No construction I/O; exact 4800/8/O/1, disabled flow control, finite timeouts; mismatch fails with cleanup. | Production wrapper with an instrumented injected driver. |
| SI02 / EX01-F01/F02 | Open fake driver; write once/concurrently, inject short/failed write. | Complete ordered writes, no interleaving, typed errors, no hidden replay or success claim. | Captured driver calls and counts, including failure paths. |
| SI03 / EX01-F01/F04 | Scripted fragmented/coalesced byte input and empty timeout reads. | Exact nonempty chunks preserved; no parsing, bytes lost, or empty successful read. | Independent chunk fixtures through the production wrapper. |
| SI04 / EX01-F01-F04 | Open/closed/pending-I/O states; cancel, fail, close twice, reopen explicitly. | Event loop remains responsive; bounded cleanup; errors on unavailable I/O; no leaked or competing handle. | Heartbeat, task completion, driver-close records, timeout bounds. |
| SI05 / EX04 | Production diagnostic UI/server and the Milestone 1 transport; open/write/read/close, disconnect/reconnect browser. | Exact hex/settings/status/errors; invalid hex writes nothing; HTTP snapshot, WS updates, polling fallback; no motor-state inference. | Server/browser integration; requires application components beyond this standalone module. |
| SI06 / EX01 real | Approved read-only rig and independently captured non-moving request/reply fixture. | Genuine TX/RX and effective-setting evidence; finite cleanup; no motion, fallback, or outside-allowlist traffic. | Actual production driver and installed adapter/device. |

**Verification status.** SI01-SI04 and the fake-driver EX01 variants (EX01-F01-F04) **passed** through the production transport with an injected fake driver: `python -m pytest tests/test_serial_interface.py -q --strict-markers` (25 tests). The rig-profile loader and the placeholder example rig document **passed**: `python -m pytest tests/test_rig_profile.py -q --strict-markers` (6 tests). An isolated-import check confirmed the transport can be imported and exercised without FastAPI, `curtain_control`, `curtain_control_app.controller`, `curtain_control_app.sdn_api`, or `curtain_control_app.sdn_sim`. The full non-hardware suite, including the retained initial-system tests, **passed**: `python -m pytest -q --strict-markers -m "not hardware"` (58 tests).

SI06 and the real variant of EX01 are implemented in `tests/test_serial_interface_hardware.py` and documented in the [hardware rig runbook](../tests/hardware_rig_runbook.md), but **not run**: no approved rig was available in this environment. The harness was verified to skip by default without opening a port, to fail visibly rather than skip when `--rig-config` names a missing or invalid profile, and to raise a typed `SdnTransportError` (not a false pass) when pointed at the placeholder profile with no physical adapter attached. SI05/EX04 require browser/server integration and remain the scope of the separate [M1-serial-diagnostics](../docs/work/m1-serial-diagnostics.md) task. Do not describe SI06 or SI05 as passed until their linked evidence exists.

## Design

### Dependencies

| Dependency | Purpose and boundary |
|---|---|
| Python 3.11+ standard library | `asyncio`, locks, bounded caller deadlines, and thread offloading for blocking I/O. |
| `pyserial` | Real OS serial driver only; load when real transport is active. Injected-driver tests need no actual port. Declared in `requirements.txt` now that Milestone 1 is active. |
| Validated settings, currently `SerialConfig` in [config.py](../curtain_control_app/config.py) | Construction input only; Pydantic validates settings at the boundary. No YAML/file reads inside the transport. |
| Shared typed transport error | `SdnTransportError` is defined in `curtain_control_app/serial_interface.py` and importable without SDN codecs or controller services. A future shared byte-backend contract may re-export it for `SdnSim`/`SdnApi`; it does not need to move. |
| Operating system and adapter driver | Installed USB serial support, correct adapter path, service-user port permissions, and appropriate half-duplex direction behavior. Raspberry Pi/Linux is the deployment target; Windows tests may inject a driver or explicitly configure a COM port. |
| Development dependencies | pytest and pytest-asyncio for isolated integration/lifecycle tests; no hardware, network provider, SQL, web server, scheduler, or SdnSim needed for SI01-SI04. `pydantic` validates the SI06 rig profile (`tests/helpers/rig_profile.py`); no `jsonschema` dependency was added. |

### Components and Interactions

```mermaid
flowchart LR
	Caller[Milestone 1 diagnostics or later SdnApi] -->|validated settings and optional driver factory| Transport[SerialInterface]
	Caller -->|open / read / write / close| Transport
	Transport --> Lock[One write-serialization lock]
	Lock --> Driver[One synchronous serial driver]
	Transport -->|threaded read and lifecycle calls| Driver
	Driver <-->|raw RS-485 bytes| Adapter[USB adapter and bus]
	Transport -->|raw chunks or typed errors| Caller
```

Keep one handle and one write lock. Thread offloading is an implementation mechanism, not another service. Use ordinary start/close calls, without leases, ownership registries, or reference counts. The application ensures one active reader/writer path: Milestone 1 diagnostics use this interface; from Milestone 2 `SdnApi` performs serial I/O and diagnostic views consume its hooks instead of opening a second reader. From Milestone 3 movement requests enter through Controller policy. Later `SdnSim` substitutes at the same asynchronous byte boundary; it is not required to construct or verify the Milestone 1 transport.

Only `SdnApi` interprets framing, checksum, addresses, responses, or protocol timing. Motor targets, observations, priority, and movement verification remain Controller responsibilities. The diagnostic server owns its bounded buffers and safe HTTP/WebSocket presentation; this module returns bytes and errors only.
