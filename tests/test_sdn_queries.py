"""Read-only SDN integration test against an explicitly approved ser2net rig."""
import os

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
    motor = int(os.environ.get("CURTAINCONTROL_SDN_MOTOR", "0x6796e"), 0)
    controller = os.environ.get("CURTAINCONTROL_SDN_CONTROLLER")
    if controller is None or int(controller, 0) != CONTROLLER_ADDRESS:
        pytest.fail("Set CURTAINCONTROL_SDN_CONTROLLER=0x000001 only if that fixed source is unused")
    if CONTROLLER_ADDRESS == motor:
        pytest.fail("Controller and motor SDN addresses must differ")
    build_query(Command.GET_MOTOR_POSITION, motor)

    api = SdnApi(host, port)
    await api.start()
    try:
        position = await api.get_position(motor, timeout=2.0)
        status = await api.get_status(motor, timeout=2.0)
        assert position.address == status.address == motor
        assert position.source == status.source == "query"
        assert position.position_percent is not None
        assert status.motor_status is not None
        assert position.connection_generation == status.connection_generation
        assert position.frame_sequence < status.frame_sequence
    finally:
        await api.close()
    assert not api.connected