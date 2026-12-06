"""SI06 real-hardware acceptance (read-only). Opt-in via --rig-config.

This test never opens a real adapter by default. A missing --rig-config
skips it (hardware acceptance not run); an explicitly supplied but invalid
profile fails the session instead of silently skipping. It never falls back
to a mock driver and issues no movement or stop command.

Module specification: ModuleSpec/SerialInterfaceSpec.md#module-specification
(Hardware Example: EX01 / SI06).
"""
from __future__ import annotations

import asyncio
import time
from datetime import datetime, timezone

import pytest

from curtain_control_app.config import SerialConfig
from curtain_control_app.serial_interface import SerialInterface
from helpers.rig_profile import RigProfile

pytestmark = pytest.mark.hardware


@pytest.mark.asyncio
async def test_si06_real_serial_read_only_acceptance(rig_profile: RigProfile) -> None:
    """EX01 real variant: open the approved adapter, send the one approved
    non-moving request, record the genuine reply and effective settings, and
    close in a finally block. No mock fallback may pass this case."""
    adapter = rig_profile.adapter
    settings = SerialConfig(
        port=adapter.port, baudrate=adapter.baudrate, bytesize=adapter.bytesize,
        parity=adapter.parity, stopbits=adapter.stopbits,
    )
    fixture = rig_profile.read_only_fixture
    transport = SerialInterface(settings)  # no injected driver: real pyserial
    received: list[bytes] = []
    effective = None
    start = time.monotonic()
    try:
        await transport.open()
        effective = transport.effective_settings
        assert effective is not None, "no effective settings reported after open()"
        assert effective.baudrate == adapter.baudrate
        await transport.write(fixture.request_bytes)
        chunk = await asyncio.wait_for(transport.read(), timeout=fixture.timeout_seconds)
        received.append(chunk)
    finally:
        await transport.close()
    elapsed = time.monotonic() - start

    assert received and received[0], "no reply received from the approved read-only fixture"
    if fixture.expected_response_bytes:
        assert received[0] == fixture.expected_response_bytes

    print(
        f"SI06 rig={rig_profile.rig_identity} at={datetime.now(timezone.utc).isoformat()} "
        f"effective={effective} rx_hex={received[0].hex()} elapsed_s={elapsed:.3f}"
    )
