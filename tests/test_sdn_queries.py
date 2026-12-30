"""Opt-in SDN hardware cases against an explicitly approved ser2net rig."""
import asyncio
import math
import os
import sys
import time

import pytest

from curtain_control_app.sdn_api import (
    CONTROLLER_ADDRESS, Command, MotorFeedback, MoveType, SdnApi, SdnError, VerifiedMove, build_query,
)


pytestmark = [
    pytest.mark.hardware,
    pytest.mark.asyncio,
    pytest.mark.skipif(os.environ.get("CURTAINCONTROL_LIVE_SDN") != "1",
                       reason="requires opt-in for an approved live ser2net rig"),
]

SUNROOM_MOTORS = (0x067944, 0x067D0E, 0x6796E)
SUNROOM_IDS = [f"{motor:06X}" for motor in SUNROOM_MOTORS]
DEFAULT_TRAVEL_TIMEOUT = 5.0


@pytest.fixture
def reply_timeout():
    timeout = float(os.environ.get("CURTAINCONTROL_SDN_REPLY_TIMEOUT", "2.0"))
    if not 0 < timeout < math.inf:
        pytest.fail("CURTAINCONTROL_SDN_REPLY_TIMEOUT must be positive and finite")
    return timeout


@pytest.fixture
async def api(reply_timeout):
    host = os.environ.get("CURTAINCONTROL_SDN_HOST", "192.168.1.89")
    port = int(os.environ.get("CURTAINCONTROL_SDN_PORT", "2000"))
    if os.environ.get("CURTAINCONTROL_SDN_CONTROLLER") != f"0x{CONTROLLER_ADDRESS:06X}":
        pytest.fail("Confirm the fixed controller source is unused before enabling the live rig")
    connection = SdnApi(host, port)
    await connection.start()
    try:
        yield connection
    finally:
        await connection.close()
    assert not connection.connected


async def test_position_and_status_through_live_ser2net(api, reply_timeout):
    motor = os.environ.get("CURTAINCONTROL_SDN_MOTOR", "0x06796E")
    build_query(Command.GET_MOTOR_POSITION, motor)
    motor_address = int(motor, 16)
    assert motor_address != CONTROLLER_ADDRESS
    started = time.monotonic()
    position = await api.get_position(motor, timeout=reply_timeout)
    position_duration = time.monotonic() - started
    started = time.monotonic()
    status = await api.get_status(motor, timeout=reply_timeout)
    status_duration = time.monotonic() - started
    assert position.address == status.address == motor_address
    assert position.source == status.source == "query"
    assert position.position_percent is not None
    assert status.motor_status is not None
    assert position.connection_generation == status.connection_generation
    assert position.frame_sequence < status.frame_sequence
    print(f"Position {position_duration:.3f}s, status {status_duration:.3f}s "
          f"(call durations include bus pacing; reply timeout {reply_timeout:g}s)")


async def _read_status(api, motor, timeout):
    report = await api.get_status(motor, timeout=timeout)
    assert report.address == motor and report.source == "query"
    assert report.connection_generation == api.connection_generation
    assert report.motor_status is not None
    return report.motor_status


async def _read_position_report(api, motor, timeout) -> MotorFeedback:
    report = await api.get_position(motor, timeout=timeout)
    assert report.address == motor and report.source == "query"
    assert report.connection_generation == api.connection_generation
    assert report.position_percent is not None and 0 <= report.position_percent <= 100
    return report


async def _read_position(api, motor, timeout):
    return (await _read_position_report(api, motor, timeout)).position_percent


async def _read_pulses(api, motor, timeout):
    report = await _read_position_report(api, motor, timeout)
    assert report.pulse_count is not None, "position reply did not include a pulse count"
    return report.pulse_count


@pytest.mark.parametrize("motor", SUNROOM_MOTORS, ids=SUNROOM_IDS)
async def test_sunroom_status(api, motor, reply_timeout):
    print(f"0x{motor:06X} status: {await _read_status(api, motor, reply_timeout)}")


@pytest.mark.parametrize("motor", SUNROOM_MOTORS, ids=SUNROOM_IDS)
async def test_sunroom_position(api, motor, reply_timeout):
    print(f"0x{motor:06X} position: {await _read_position(api, motor, reply_timeout)}%")


@pytest.fixture
def approved_motion_motor(motor):
    if os.environ.get("CURTAINCONTROL_SDN_MOTION_MOTOR") != f"0x{motor:06X}":
        pytest.skip("motion requires separate opt-in for this motor address")


@pytest.fixture
def motion_approval(approved_motion_motor):
    low = int(os.environ["CURTAINCONTROL_SDN_SAFE_MIN"])
    high = int(os.environ["CURTAINCONTROL_SDN_SAFE_MAX"])
    deadline = float(os.environ.get("CURTAINCONTROL_SDN_TRAVEL_TIMEOUT", str(DEFAULT_TRAVEL_TIMEOUT)))
    tolerance = int(os.environ["CURTAINCONTROL_SDN_POSITION_TOLERANCE"])
    if not (0 <= low <= high <= 100 and 0 < deadline < math.inf and 0 <= tolerance <= high - low):
        pytest.fail("invalid approved travel range, travel deadline, or position tolerance")
    return low, high, deadline, tolerance


@pytest.fixture
def pulse_motion_approval(approved_motion_motor):
    keys = ("CURTAINCONTROL_SDN_PULSE_MIN", "CURTAINCONTROL_SDN_PULSE_MAX",
            "CURTAINCONTROL_SDN_TARGET_PULSES")
    try:
        low, high, target = (int(os.environ[key]) for key in keys)
        deadline = float(os.environ.get("CURTAINCONTROL_SDN_TRAVEL_TIMEOUT", str(DEFAULT_TRAVEL_TIMEOUT)))
    except (KeyError, ValueError) as error:
        pytest.fail(f"configure integer pulse limits and target and a valid travel deadline: {error}")
    if not (0 <= low < target < high <= 0xFFFF and 0 < deadline < math.inf):
        pytest.fail("pulse target must be strictly between approved limits; deadline must be positive and finite")
    tolerance = max(10, (high - low) * 2 // 100)
    return low, high, target, deadline, tolerance


@pytest.fixture
def wink_observer(motion_approval):
    if os.environ.get("CURTAINCONTROL_SDN_WINK_VERIFIED") != "1":
        pytest.skip("unsupported until this motor's wink profile and safe travel are verified")
    if not sys.stdin.isatty():
        pytest.fail("wink requires a live observer on an interactive terminal (run pytest with -s)")


@pytest.mark.motion
@pytest.mark.parametrize("motor", SUNROOM_MOTORS, ids=SUNROOM_IDS)
async def test_sunroom_wink(motor, motion_approval, wink_observer, api, reply_timeout):
    low, high, _, _ = motion_approval
    actual = await _read_position(api, motor, reply_timeout)
    assert low <= actual <= high, "initial position is outside the approved range"
    receipt = await api.wink(motor)
    assert receipt.motor == motor and receipt.command == Command.CTRL_WINK
    observed = input(f"Did motor 0x{motor:06X} visibly perform the identification movement? [yes/no] ")
    assert observed.strip().lower() == "yes", "wink movement was not independently observed"


@pytest.mark.motion
@pytest.mark.parametrize("motor", SUNROOM_MOTORS, ids=SUNROOM_IDS)
async def test_sunroom_move_and_restore(motor, pulse_motion_approval, api, reply_timeout):
    low, high, target_pulses, deadline, tolerance = pulse_motion_approval
    initial = await _read_pulses(api, motor, reply_timeout)
    assert low <= initial <= high, "initial position is outside the approved pulse range"
    if initial in (low, high):
        pytest.skip("initial position is at a pulse limit; an absolute pulse move cannot restore it")
    if abs(initial - target_pulses) <= tolerance:
        pytest.skip("initial position is already within landing tolerance of the pulse target")

    last_position = initial

    async def move_and_verify(target):
        nonlocal last_position
        receipt = await api.move(motor, move_type=MoveType.PULSES, value=target,
                                 verified=VerifiedMove(motor, MoveType.PULSES, target))
        assert receipt.motor == motor and receipt.command == Command.CTRL_MOVETO
        while True:
            last_position = await _read_pulses(api, motor, reply_timeout)
            status = await _read_status(api, motor, reply_timeout)
            assert low <= last_position <= high, "position left the approved travel range"
            assert status not in ("blocked", "locked"), f"motor reports {status}"
            if status == "stopped" and abs(last_position - target) <= tolerance:
                return
            await asyncio.sleep(0.25)

    try:
        await asyncio.wait_for(move_and_verify(target_pulses), deadline)
        await asyncio.wait_for(move_and_verify(initial), deadline)
    except (AssertionError, SdnError, asyncio.TimeoutError) as error:
        pytest.fail(f"0x{motor:06X} travel failed ({type(error).__name__}: {error}); "
                    f"initial {initial} pulses, last read {last_position} pulses; check rig before recovery")
    print(f"0x{motor:06X} verified target {target_pulses} pulses and restored to {last_position} pulses "
          f"(initial {initial}, tolerance +/-{tolerance} pulses)")