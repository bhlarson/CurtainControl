"""EX01-DIAG: executable diagnostic example exercising the production
SerialInterface, independently of any application, SDN protocol, or device.

Run from the repository root:
    python -m examples.serial_interface  # list OS-visible serial ports
    python -m examples.serial_interface --mode fake --timeout 1.0

    # Real adapter, no motor/bus attached: wire the adapter's TX conductor
    # to its RX conductor (loopback) instead of to a motor:
    python -m examples.serial_interface --mode loopback --port /dev/ttyUSB0

This never opens a real port unless --mode loopback is explicitly selected,
and loopback never sends a command to a motor -- the adapter must be wired
to itself, disconnected from the SDN bus, for that mode. Real device
acceptance (SI06, one approved read-only exchange) is a separate opt-in
pytest harness: see tests/test_serial_interface_hardware.py and
tests/hardware_rig_runbook.md. This script does not duplicate that path.

Module specification: ModuleSpec/SerialInterfaceSpec.md#module-specification
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    # Allow running this file directly by path (e.g., an editor's "Run/Debug
    # Python File", or "python examples/serial_interface.py"), not only as
    # "python -m examples.serial_interface". Running by file path sets
    # sys.path[0] to this script's own directory (examples/), not the
    # repository root, so curtain_control_app would otherwise not be
    # importable. "python -m" already sets __package__ to "examples", so
    # this branch is skipped in that case.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from curtain_control_app.config import SerialConfig
from curtain_control_app.serial_interface import SdnTransportError, SerialInterface


class _FakeDriver:
    """Deterministic in-process driver; used only by --mode fake."""

    def __init__(self, **options: Any) -> None:
        self.options = options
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


# --------------------------------------------------------------- shared sequences


async def sequence_open_close(transport: SerialInterface) -> dict[str, Any]:
    """Sequence 1: open/close round trip, idempotent repeated open, and
    effective settings reported and verified during open()."""
    assert not transport.is_open and transport.effective_settings is None
    await transport.open()
    await transport.open()  # repeated open must not create a second handle
    effective = transport.effective_settings
    assert transport.is_open and effective is not None
    return {"effective_settings": asdict(effective)}


async def sequence_write_then_read(
    transport: SerialInterface, data: bytes, timeout_seconds: float,
) -> dict[str, Any]:
    """Sequence 2: one complete write, then a bounded wait for one reply chunk."""
    await transport.write(data)
    chunk = await asyncio.wait_for(transport.read(), timeout=timeout_seconds)
    return {"sent_hex": data.hex(), "received_hex": chunk.hex()}


async def sequence_loopback_patterns(
    transport: SerialInterface, patterns: list[bytes], timeout_seconds: float,
) -> dict[str, Any]:
    """Sequence 3 (loopback only): each pattern must read back byte-exact.

    Requires the adapter's TX conductor wired to its RX conductor (with
    signal ground common), disconnected from any motor. This validates the
    OS driver, cable, and adapter alone; no SDN device is involved."""
    results = []
    for pattern in patterns:
        await transport.write(pattern)
        received = b""
        while len(received) < len(pattern):
            received += await asyncio.wait_for(transport.read(), timeout=timeout_seconds)
        results.append({
            "sent_hex": pattern.hex(),
            "received_hex": received.hex(),
            "exact_match": received == pattern,
        })
    return {"loopback_patterns": results}


async def sequence_read_timeout_without_data(
    transport: SerialInterface, timeout_seconds: float,
) -> dict[str, Any]:
    """Sequence 4 (loopback only): with nothing sent, a bounded read() must
    time out rather than fabricate a chunk or raise a device-failure error."""
    try:
        await asyncio.wait_for(transport.read(), timeout=timeout_seconds)
    except asyncio.TimeoutError:
        return {"timed_out_without_fabricated_data": True}
    raise AssertionError("read() returned data with nothing sent")


async def sequence_closed_rejects_io(transport: SerialInterface) -> dict[str, Any]:
    """Sequence 5: after close(), read/write raise a typed error -- never an
    empty successful read or a silently accepted write."""
    await transport.close()
    rejected = {"read": False, "write": False}
    try:
        await transport.read()
    except SdnTransportError:
        rejected["read"] = True
    try:
        await transport.write(b"\x00")
    except SdnTransportError:
        rejected["write"] = True
    assert rejected["read"] and rejected["write"]
    return rejected


# --------------------------------------------------------------- modes


async def run_fake(timeout_seconds: float) -> dict[str, Any]:
    settings = SerialConfig(port="FAKE", baudrate=4800, bytesize=8, parity="odd", stopbits=1)
    transport = SerialInterface(settings, serial_factory=_FakeDriver)
    result: dict[str, Any] = {"mode": "fake"}
    result["sequence_1_open_close"] = await sequence_open_close(transport)
    result["sequence_2_write_then_read"] = await sequence_write_then_read(
        transport, b"\x12\x34", timeout_seconds)
    result["sequence_5_closed_rejects_io"] = await sequence_closed_rejects_io(transport)
    return result


async def run_loopback(port: str, baudrate: int, timeout_seconds: float) -> dict[str, Any]:
    settings = SerialConfig(port=port, baudrate=baudrate, bytesize=8, parity="odd", stopbits=1)
    transport = SerialInterface(settings)  # no injected driver: real pyserial
    patterns = [bytes([0x00]), bytes([0xFF]), bytes(range(16)), b"\x55" * 8]
    result: dict[str, Any] = {"mode": "loopback", "port": port}
    try:
        result["sequence_1_open_close"] = await sequence_open_close(transport)
        result["sequence_4_read_timeout_without_data"] = await sequence_read_timeout_without_data(
            transport, min(timeout_seconds, 0.5))
        result["sequence_3_loopback_patterns"] = await sequence_loopback_patterns(
            transport, patterns, timeout_seconds)
    finally:
        result["sequence_5_closed_rejects_io"] = await sequence_closed_rejects_io(transport)
    return result


def scan_ports() -> dict[str, Any]:
    from serial.tools import list_ports

    return {"mode": "scan", "ports": [
        {"device": port.device, "description": port.description, "hwid": port.hwid}
        for port in sorted(list_ports.comports())
    ]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--mode", choices=["scan", "fake", "loopback"], default="scan",
        help="scan: list local serial ports without opening them (default). "
             "fake: in-process driver, no port. "
             "loopback: real adapter with TX wired to RX; no motor/bus attached.",
    )
    parser.add_argument("--port", help="OS serial device path, required for --mode loopback")
    parser.add_argument("--baudrate", type=int, default=4800)
    parser.add_argument("--timeout", type=float, default=1.0, help="per-read bounded wait, in seconds")
    args = parser.parse_args(argv)

    if args.mode == "loopback" and not args.port:
        parser.error("--mode loopback requires --port")

    try:
        if args.mode == "scan":
            result = scan_ports()
        elif args.mode == "fake":
            result = asyncio.run(run_fake(args.timeout))
        else:
            result = asyncio.run(run_loopback(args.port, args.baudrate, args.timeout))
    except SdnTransportError as error:
        print(json.dumps({
            "mode": args.mode,
            "error": f"transport error: {error}",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }, indent=2))
        return 1
    except asyncio.TimeoutError:
        print(json.dumps({
            "mode": args.mode,
            "error": "no reply within the bounded timeout; check wiring (loopback requires "
                     "TX tied to RX) or increase --timeout",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }, indent=2))
        return 1
    except OSError as error:
        if args.mode != "scan":
            raise
        print(json.dumps({"mode": "scan", "error": f"port enumeration failed: {error}"}), file=sys.stderr)
        return 1

    result["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
