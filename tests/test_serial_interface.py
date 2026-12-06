"""Standalone SerialInterface acceptance tests (SI01-SI04).

Exercises the production transport through its public API only, with an
injected fake driver. No application configuration loading, FastAPI,
SdnApi, SdnSim, or Controller is imported. No real serial port is opened.

Module specification: ModuleSpec/SerialInterfaceSpec.md#module-specification
"""
from __future__ import annotations

import asyncio
import time
from typing import Any

import pytest

from curtain_control_app.config import SerialConfig
from curtain_control_app.serial_interface import (
    EffectiveSerialSettings,
    SdnTransportError,
    SerialInterface,
)


class FakeDriver:
    """Deterministic synchronous driver used by every mock test below."""

    def __init__(self, **options: Any) -> None:
        self.options = options
        for name, value in options.items():
            setattr(self, name, value)
        self.in_waiting = 0
        self.chunks: list[bytes] = [b"\xAB", b"\xCD\xEF"]
        self.writes: list[bytes] = []
        self.closed = False

    def read(self, size: int) -> bytes:
        return self.chunks.pop(0) if self.chunks else b""

    def write(self, data: bytes) -> int:
        self.writes.append(bytes(data))
        return len(data)

    def flush(self) -> None:
        pass

    def close(self) -> None:
        self.closed = True


class ShortWriteDriver(FakeDriver):
    def write(self, data: bytes) -> int:
        self.writes.append(bytes(data))
        return max(len(data) - 1, 0)


class OpenFailureDriver:
    def __init__(self, **_options: Any) -> None:
        raise OSError("simulated adapter unavailable")


class MismatchedBaudDriver(FakeDriver):
    """Reports an effective baud rate that differs from the request."""

    def __init__(self, **options: Any) -> None:
        super().__init__(**options)
        self.baudrate = 9600


class SlowDriver(FakeDriver):
    """Blocks briefly per read, like a real driver's finite timeout."""

    def __init__(self, **options: Any) -> None:
        super().__init__(**options)
        self.reads_while_open = 0

    def read(self, size: int) -> bytes:
        time.sleep(0.03)
        if not self.closed:
            self.reads_while_open += 1
        return b""


def make_factory(cls: type = FakeDriver):
    drivers: list[Any] = []

    def factory(**options: Any) -> Any:
        driver = cls(**options)
        drivers.append(driver)
        return driver

    return factory, drivers


def settings(**overrides: Any) -> SerialConfig:
    base = {"port": "FAKE", "baudrate": 4800, "bytesize": 8, "parity": "odd", "stopbits": 1}
    base.update(overrides)
    return SerialConfig(**base)


# --------------------------------------------------------------- SI01: settings and open


def test_si01_construction_performs_no_driver_io() -> None:
    factory, drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    assert not transport.is_open
    assert transport.effective_settings is None
    assert drivers == []


@pytest.mark.asyncio
async def test_si01_open_reports_effective_settings_matching_request() -> None:
    factory, drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    try:
        await transport.open()
        assert transport.is_open
        effective = transport.effective_settings
        assert effective == EffectiveSerialSettings(
            port="FAKE", baudrate=4800, bytesize=8, parity="odd", stopbits=1,
        )
        assert drivers[0].options["parity"] == "O"
    finally:
        await transport.close()
    assert transport.effective_settings is None
    assert drivers[0].closed


@pytest.mark.asyncio
async def test_si01_open_uses_documented_defaults_and_disables_flow_control() -> None:
    """SI01: 4800/8/odd/1, disabled flow control, and finite I/O timeouts."""
    factory, drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    try:
        await transport.open()
        options = drivers[0].options
        assert options["port"] == "FAKE"
        assert options["baudrate"] == 4800
        assert options["bytesize"] == 8
        assert options["parity"] == "O"
        assert options["stopbits"] == 1
        assert options["xonxoff"] is False
        assert options["rtscts"] is False
        assert options["dsrdtr"] is False
        assert 0 < options["timeout"] < float("inf")
        assert 0 < options["write_timeout"] < float("inf")
    finally:
        await transport.close()


@pytest.mark.asyncio
async def test_si01_effective_setting_mismatch_fails_open_and_releases_handle() -> None:
    factory, drivers = make_factory(MismatchedBaudDriver)
    transport = SerialInterface(settings(), serial_factory=factory)
    with pytest.raises(SdnTransportError):
        await transport.open()
    assert not transport.is_open
    assert transport.effective_settings is None
    assert drivers[0].closed  # the partially initialized handle was released


# --------------------------------------------------------------- SI02: ordered writes


@pytest.mark.asyncio
async def test_si02_write_is_a_single_complete_ordered_driver_call() -> None:
    factory, drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    try:
        await transport.open()
        await transport.write(b"\x12\x34")
        assert drivers[0].writes == [b"\x12\x34"]
    finally:
        await transport.close()


@pytest.mark.asyncio
async def test_si02_short_write_raises_typed_error_without_resend() -> None:
    factory, drivers = make_factory(ShortWriteDriver)
    transport = SerialInterface(settings(), serial_factory=factory)
    try:
        await transport.open()
        with pytest.raises(SdnTransportError):
            await transport.write(b"\x12\x34")
        assert drivers[0].writes == [b"\x12\x34"]  # one attempt, no automatic replay
    finally:
        await transport.close()


@pytest.mark.asyncio
async def test_si02_concurrent_writes_serialize_without_interleaving() -> None:
    factory, drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    try:
        await transport.open()
        first, second = b"\x01" * 4, b"\x02" * 4
        await asyncio.gather(transport.write(first), transport.write(second))
        writes = drivers[0].writes
        assert len(writes) == 2
        assert writes[0] in (first, second) and writes[1] in (first, second)
        assert writes[0] != writes[1]  # each sequence delivered exactly once, uninterleaved
    finally:
        await transport.close()


class FailingWriteDriver(FakeDriver):
    def write(self, data: bytes) -> int:
        raise OSError("simulated write failure")


@pytest.mark.asyncio
async def test_si02_driver_write_exception_raises_typed_error() -> None:
    factory, _drivers = make_factory(FailingWriteDriver)
    transport = SerialInterface(settings(), serial_factory=factory)
    try:
        await transport.open()
        with pytest.raises(SdnTransportError):
            await transport.write(b"\x12\x34")
    finally:
        await transport.close()


# --------------------------------------------------------------- SI03: chunked reads


@pytest.mark.asyncio
async def test_si03_chunked_reads_preserve_exact_bytes() -> None:
    factory, _drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    try:
        await transport.open()
        first = await asyncio.wait_for(transport.read(), timeout=1.0)
        second = await asyncio.wait_for(transport.read(), timeout=1.0)
        assert (first, second) == (b"\xAB", b"\xCD\xEF")
    finally:
        await transport.close()


@pytest.mark.asyncio
async def test_si03_empty_timeout_reads_never_fabricate_a_chunk() -> None:
    class EmptyThenDataDriver(FakeDriver):
        def __init__(self, **options: Any) -> None:
            super().__init__(**options)
            self._empty_reads = 0

        def read(self, size: int) -> bytes:
            if self._empty_reads < 3:
                self._empty_reads += 1
                return b""
            return super().read(size)

    factory, drivers = make_factory(EmptyThenDataDriver)
    transport = SerialInterface(settings(), serial_factory=factory)
    try:
        await transport.open()
        chunk = await asyncio.wait_for(transport.read(), timeout=1.0)
        assert chunk == b"\xAB"
        assert drivers[0]._empty_reads == 3  # waited through every empty timeout
    finally:
        await transport.close()


# --------------------------------------------------------------- SI04: lifecycle


@pytest.mark.asyncio
async def test_si04_repeated_open_does_not_create_a_second_handle() -> None:
    factory, drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    try:
        await transport.open()
        await transport.open()
        assert len(drivers) == 1
    finally:
        await transport.close()


@pytest.mark.asyncio
async def test_si04_close_is_harmless_when_repeated() -> None:
    factory, _drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    await transport.open()
    await transport.close()
    await transport.close()  # must not raise
    assert not transport.is_open


@pytest.mark.asyncio
async def test_si04_read_after_close_raises_typed_closed_error() -> None:
    factory, _drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    await transport.open()
    await transport.close()
    with pytest.raises(SdnTransportError):
        await transport.read()


@pytest.mark.asyncio
async def test_si04_write_after_close_raises_typed_closed_error() -> None:
    factory, _drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    await transport.open()
    await transport.close()
    with pytest.raises(SdnTransportError):
        await transport.write(b"\x00")


@pytest.mark.asyncio
async def test_si04_failed_open_leaves_closed_state_with_harmless_cleanup() -> None:
    """EX01-F03: a failing factory must not leak a handle or silently reopen."""
    factory, _drivers = make_factory(OpenFailureDriver)
    transport = SerialInterface(settings(), serial_factory=factory)
    with pytest.raises(SdnTransportError):
        await transport.open()
    assert not transport.is_open
    await transport.close()  # harmless even though open never succeeded
    with pytest.raises(SdnTransportError):
        await transport.read()
    with pytest.raises(SdnTransportError):
        await transport.write(b"\x00")


@pytest.mark.asyncio
async def test_si04_pending_read_is_responsive_and_closes_without_fabricated_data() -> None:
    """EX01-F04: a pending read must not block the event loop and must raise
    a typed closed error -- never an empty successful read -- once closed."""
    factory, drivers = make_factory(SlowDriver)
    transport = SerialInterface(settings(), serial_factory=factory)
    await transport.open()

    heartbeat_ticks = 0

    async def heartbeat() -> None:
        nonlocal heartbeat_ticks
        for _ in range(10):
            await asyncio.sleep(0.01)
            heartbeat_ticks += 1

    read_task = asyncio.create_task(transport.read())
    heartbeat_task = asyncio.create_task(heartbeat())
    await asyncio.sleep(0.05)  # let at least one blocking read start
    await transport.close()

    await heartbeat_task
    assert heartbeat_ticks == 10  # the event loop kept running during the blocking read

    with pytest.raises(SdnTransportError):
        await read_task
    assert drivers[0].closed


@pytest.mark.asyncio
async def test_si04_reopen_after_close_uses_a_fresh_connection() -> None:
    factory, drivers = make_factory()
    transport = SerialInterface(settings(), serial_factory=factory)
    await transport.open()
    await transport.close()
    await transport.open()
    try:
        assert transport.is_open
        assert len(drivers) == 2  # a fresh handle, not the closed one
    finally:
        await transport.close()


class FailingCloseDriver(FakeDriver):
    def close(self) -> None:
        self.closed = True
        raise OSError("simulated close failure")


@pytest.mark.asyncio
async def test_si04_close_failure_is_observable_but_repeated_close_stays_harmless() -> None:
    factory, drivers = make_factory(FailingCloseDriver)
    transport = SerialInterface(settings(), serial_factory=factory)
    await transport.open()
    with pytest.raises(SdnTransportError):
        await transport.close()
    assert not transport.is_open
    assert transport.effective_settings is None
    await transport.close()  # repeated close: no port left to fail again


@pytest.mark.asyncio
async def test_si04_cancelling_a_pending_read_still_lets_cleanup_release_the_driver() -> None:
    """Cancellation (not close()) interrupts a pending read; cleanup must
    still release the driver, and cancellation is not reported as a
    successful read or proof that a write never reached the driver."""
    factory, drivers = make_factory(SlowDriver)
    transport = SerialInterface(settings(), serial_factory=factory)
    await transport.open()

    read_task = asyncio.create_task(transport.read())
    await asyncio.sleep(0.05)  # let a blocking read start
    read_task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await read_task

    await transport.close()  # cleanup must still succeed after cancellation
    assert not transport.is_open
    assert drivers[0].closed


# --------------------------------------------------------------- Regression: no real port access


def test_default_collection_never_imports_pyserial_backed_hardware_path(monkeypatch: pytest.MonkeyPatch) -> None:
    """Routine (mock-only) test runs must never touch the real OS driver."""
    import serial

    def _forbidden(*_args: Any, **_kwargs: Any) -> Any:
        raise AssertionError("mock tests must never construct a real serial.Serial")

    monkeypatch.setattr(serial, "Serial", _forbidden)
    factory, _drivers = make_factory()
    # Constructing with an injected factory still must not touch serial.Serial.
    SerialInterface(settings(), serial_factory=factory)


def test_serial_interface_is_importable_and_usable_without_other_milestone_components() -> None:
    """The transport can be imported and exercised without FastAPI, the
    application entry point, Controller, SdnApi, or SdnSim."""
    script = '''
import sys

blocked = {"fastapi", "uvicorn", "curtain_control", "curtain_control_app.controller",
           "curtain_control_app.sdn_api", "curtain_control_app.sdn_sim"}


class Guard:
    def find_spec(self, fullname, path=None, target=None):
        if fullname in blocked:
            raise AssertionError("other-milestone dependency imported: " + fullname)


sys.meta_path.insert(0, Guard())

import asyncio

from curtain_control_app.config import SerialConfig
from curtain_control_app.serial_interface import SerialInterface


class Driver:
    def __init__(self, **options):
        self.closed = False

    def read(self, size):
        return b""

    def write(self, data):
        return len(data)

    def close(self):
        self.closed = True


async def main():
    transport = SerialInterface(
        SerialConfig(port="FAKE", baudrate=4800, bytesize=8, parity="odd", stopbits=1),
        serial_factory=Driver,
    )
    await transport.open()
    assert transport.is_open
    await transport.close()


asyncio.run(main())
print("serial interface isolated import ok")
'''
    import subprocess
    import sys

    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
    assert "serial interface isolated import ok" in result.stdout


# --------------------------------------------------------------- EX01-DIAG: example program


@pytest.mark.parametrize("devices", [[], ["COM10", "COM2"]])
def test_ex01_diag_default_scan_lists_ports_without_opening_them(monkeypatch, capsys, devices) -> None:
    import json

    import serial
    from serial.tools import list_ports
    from serial.tools.list_ports_common import ListPortInfo

    from examples.serial_interface import main

    ports = [ListPortInfo(device) for device in devices]
    for port in ports:
        port.description = f"Adapter on {port.device}"
        port.hwid = "test-adapter"
    monkeypatch.setattr(list_ports, "comports", lambda: ports)

    def forbidden_open(*args, **kwargs):
        pytest.fail("The default scan must not open a serial port")

    monkeypatch.setattr(serial, "Serial", forbidden_open)
    assert main([]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["mode"] == "scan"
    assert payload["ports"] == [
        {"device": device, "description": f"Adapter on {device}", "hwid": "test-adapter"}
        for device in reversed(devices)
    ]


def test_ex01_diag_scan_reports_enumeration_failure(monkeypatch, capsys) -> None:
    import json

    from serial.tools import list_ports

    from examples.serial_interface import main

    def fail_enumeration():
        raise OSError("enumeration unavailable")

    monkeypatch.setattr(list_ports, "comports", fail_enumeration)
    assert main([]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "port enumeration failed" in json.loads(output.err)["error"]


def test_ex01_diag_example_fake_mode_runs_without_a_real_port() -> None:
    """examples/serial_interface.py --mode fake must run
    end-to-end and never touch a real adapter."""
    import json
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-m", "examples.serial_interface", "--mode", "fake"],
        capture_output=True, text=True, timeout=15, cwd=root,
    )
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["mode"] == "fake"
    assert payload["sequence_1_open_close"]["effective_settings"]["baudrate"] == 4800
    assert payload["sequence_2_write_then_read"] == {"sent_hex": "1234", "received_hex": "ab"}
    assert payload["sequence_5_closed_rejects_io"] == {"read": True, "write": True}


def test_ex01_diag_example_runs_when_invoked_directly_by_file_path() -> None:
    """Reproduces a real reported failure: an editor's "Run/Debug Python
    File" (and `python examples/serial_interface.py`) invokes the script by
    its file path rather than as a module. CPython then sets sys.path[0] to
    the script's own directory (examples/), not the repository root, so
    curtain_control_app was not importable even though the process's
    current working directory was the repository root. This must succeed
    identically to `-m examples.serial_interface`."""
    import json
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    script = root / "examples" / "serial_interface.py"
    result = subprocess.run(
        [sys.executable, str(script)],
        capture_output=True, text=True, timeout=15, cwd=root,
    )
    assert result.returncode == 0, result.stderr
    assert "ModuleNotFoundError" not in result.stderr
    payload = json.loads(result.stdout)
    assert payload["mode"] == "scan"
    assert isinstance(payload["ports"], list)


def test_ex01_diag_example_runs_when_invoked_by_file_path_from_an_unrelated_directory(
    tmp_path,
) -> None:
    """The fix must not depend on the current working directory: running by
    file path sets sys.path[0] from the script's own location, independent
    of cwd, so this must also succeed when cwd is outside the repository."""
    import json
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    script = root / "examples" / "serial_interface.py"
    result = subprocess.run(
        [sys.executable, str(script)],
        capture_output=True, text=True, timeout=15, cwd=str(tmp_path),
    )
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["mode"] == "scan"
    assert isinstance(payload["ports"], list)


def test_ex01_diag_example_loopback_mode_requires_port() -> None:
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-m", "examples.serial_interface", "--mode", "loopback"],
        capture_output=True, text=True, timeout=15, cwd=root,
    )
    assert result.returncode == 2  # argparse usage error, not a silent fallback
    assert "--port" in result.stderr


def test_ex01_diag_example_reports_transport_error_as_clean_json_on_missing_port() -> None:
    """An explicitly requested real port that cannot open must fail
    visibly as structured output, not an unhandled traceback or a false pass."""
    import json
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-m", "examples.serial_interface", "--mode", "loopback",
         "--port", "DOES-NOT-EXIST", "--timeout", "0.2"],
        capture_output=True, text=True, timeout=15, cwd=root,
    )
    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["mode"] == "loopback"
    assert "transport error" in payload["error"]
