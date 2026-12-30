"""Read-only SDN integration test against an explicitly approved ser2net rig."""
import math
import os
import time

import pytest

from curtain_control_app.sdn_api import CONTROLLER_ADDRESS, Command, SdnApi, build_query


pytestmark = [
    pytest.mark.hardware,
    pytest.mark.skipif(
        os.environ.get("CURTAINCONTROL_LIVE_SDN") != "1",
        reason="requires opt-in for an approved live read-only ser2net rig",
    ),
]


@pytest.mark.asyncio
async def test_position_and_status_through_live_ser2net():
    host = os.environ.get("CURTAINCONTROL_SDN_HOST", "192.168.1.89")
    port = int(os.environ.get("CURTAINCONTROL_SDN_PORT", "2000"))
    motor = os.environ.get("CURTAINCONTROL_SDN_MOTOR", "0x06796E")
    timeout = float(os.environ.get("CURTAINCONTROL_SDN_REPLY_TIMEOUT", "2.0"))
    if not 0 < timeout < math.inf:
        pytest.fail("CURTAINCONTROL_SDN_REPLY_TIMEOUT must be positive and finite")
    controller = os.environ.get("CURTAINCONTROL_SDN_CONTROLLER")
    if controller is None or int(controller, 0) != CONTROLLER_ADDRESS:
        pytest.fail("Set CURTAINCONTROL_SDN_CONTROLLER=0x000001 only if that fixed source is unused")
    build_query(Command.GET_MOTOR_POSITION, motor)
    motor_address = int(motor, 16)
    if CONTROLLER_ADDRESS == motor_address:
        pytest.fail("Controller and motor SDN addresses must differ")

    api = SdnApi(host, port)
    await api.start()
    try:
        started = time.monotonic()
        position = await api.get_position(motor, timeout=timeout)
        position_duration = time.monotonic() - started
        started = time.monotonic()
        status = await api.get_status(motor, timeout=timeout)
        status_duration = time.monotonic() - started
        assert position.address == status.address == motor_address
        assert position.source == status.source == "query"
        assert position.position_percent is not None
        assert status.motor_status is not None
        assert position.connection_generation == status.connection_generation
        assert position.frame_sequence < status.frame_sequence
    finally:
        await api.close()
    assert not api.connected
    print(f"Position {position_duration:.3f}s, status {status_duration:.3f}s "
          f"(call durations include bus pacing; reply timeout {timeout:g}s)")