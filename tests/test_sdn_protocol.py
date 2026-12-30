"""Milestone 2 query checks using independent frames and a loopback byte peer."""
import asyncio
import sys
from contextlib import asynccontextmanager, suppress

import pytest

from curtain_control_app.sdn_api import (
    Command,
    MoveType,
    RelativeMoveType,
    SdnApi,
    SdnFeedbackEvent,
    SdnFrameEvent,
    SdnTimeoutError,
    SdnTransportError,
    SdnValidationError,
    VerifiedMove,
    build_query,
    sdn_msg,
    _encode_move_data,
)


MOTOR = 0x06796E
POSITION_REQUEST = bytes.fromhex("F3 F4 FD 00 00 02 91 86 F9 04 F6")
STATUS_REQUEST = bytes.fromhex("F1 F4 FD 00 00 02 91 86 F9 04 F4")
POSITION_REPORT = bytes.fromhex("F2 EF DF 91 86 F9 00 00 01 51 F4 9C 00 EF 07 A1")
OTHER_MOTOR = bytes.fromhex("F2 EF DF 90 86 F9 00 00 02 51 F4 9C 00 EF 07 A1")
UNSUPPORTED_NODE_FRAME = bytes.fromhex("CC F4 EE 00 00 02 91 86 F9 04 C0")
STATUS_REPORT = bytes.fromhex("F0 F0 DF 91 86 F9 00 00 01 FD 00 FF FF 07 CB")


@pytest.mark.parametrize(("mode", "value", "payload"), [
    (MoveType.DOWN_LIMIT, None, "00 00 00 00"),
    (MoveType.UP_LIMIT, None, "01 00 00 00"),
    (MoveType.IP, 16, "02 10 00 00"),
    (MoveType.PULSES, 0x1234, "03 34 12 00"),
    (MoveType.PERCENT, 66, "04 42 00 00"),
    (RelativeMoveType.NEXT_IP_DOWN, None, "00 00 00 00"),
    (RelativeMoveType.NEXT_IP_UP, None, "01 00 00 00"),
    (RelativeMoveType.PULSES_DOWN, 0x1234, "02 34 12 00"),
    (RelativeMoveType.PULSES_UP, 0xFFFF, "03 FF FF 00"),
    (RelativeMoveType.TIMED_DOWN, 25, "04 19 00 00"),
    (RelativeMoveType.TIMED_UP, 256, "05 00 01 00"),
])
@pytest.mark.asyncio
async def test_st30_move_payloads(mode, value, payload):
    assert _encode_move_data(mode, value) == bytes.fromhex(payload)
    async with open_query_peer() as (api, reader, _):
        verified = VerifiedMove(MOTOR, mode, value)
        if isinstance(mode, MoveType):
            command = Command.CTRL_MOVETO
            receipt = await api.move(MOTOR, move_type=mode, value=value, verified=verified)
            header = bytes.fromhex("FC F0 FD 00 00 02 91 86 F9")
        else:
            command = Command.CTRL_MOVEOF
            receipt = await api.relative_move(MOTOR, move_type=mode, value=value, verified=verified)
            header = bytes.fromhex("FB F0 FD 00 00 02 91 86 F9")
        body = header + bytes(byte ^ 0xFF for byte in bytes.fromhex(payload))
        expected = body + sum(body).to_bytes(2, "big")
        assert await asyncio.wait_for(reader.readexactly(len(expected)), 1.0) == expected
        assert (receipt.motor, receipt.command, receipt.connection_generation) == (
            MOTOR, command, api.connection_generation,
        )


def test_query_address_encoding():
    fixture = bytes.fromhex("F3 F4 FD 00 00 A5 F8 A0 F9 06 1A")
    for address in ("0x65f07", 417543):
        assert build_query(Command.GET_MOTOR_POSITION, address, 0xA5) == fixture
    assert SdnApi.somfy_msg(src_addr=0xA5, dest_addr=0x065F07, cmd=Command.GET_MOTOR_POSITION) == fixture
    for legacy_encoder in (sdn_msg, SdnApi.SdnMsg):
        assert legacy_encoder(source_address=0xA5, destination_address=0x065F07,
                              command=Command.GET_MOTOR_POSITION) == fixture


@asynccontextmanager
async def open_query_peer():
    connection = asyncio.get_running_loop().create_future()
    server = await asyncio.start_server(lambda reader, writer: connection.set_result((reader, writer)),
                                        "127.0.0.1", 0)
    api = SdnApi("127.0.0.1", server.sockets[0].getsockname()[1])
    async with server:
        try:
            await api.start()
            reader, writer = await asyncio.wait_for(connection, 1.0)
            yield api, reader, writer
        finally:
            await api.close()
            if connection.done() and not connection.cancelled():
                _, writer = connection.result()
                writer.close()
                await writer.wait_closed()


async def read_feedback(events):
    while True:
        event = await asyncio.wait_for(events.get(), 1.0)
        if isinstance(event, SdnFeedbackEvent):
            return event.feedback


@pytest.mark.asyncio
async def test_move_and_stop_write_exact_frames_without_waiting_for_feedback():
    async with open_query_peer() as (api, reader, _):
        for move_type, wire in (
            (None, "FC F0 FD 00 00 02 91 86 F9 FB DE FF FF 08 D2"),
            (MoveType.UP_LIMIT, "FC F0 FD 00 00 02 91 86 F9 FE FF FF FF 08 F6"),
            (MoveType.DOWN_LIMIT, "FC F0 FD 00 00 02 91 86 F9 FF FF FF FF 08 F7"),
        ):
            if move_type is None:
                receipt = await api.move("0x6796e", value=33)
            else:
                receipt = await api.move(MOTOR, move_type=move_type)
            expected = bytes.fromhex(wire)
            assert await asyncio.wait_for(reader.readexactly(len(expected)), 1.0) == expected
            assert (receipt.motor, receipt.command, receipt.connection_generation) == (
                MOTOR, Command.CTRL_MOVETO, api.connection_generation,
            )
        receipt = await api.stop(MOTOR)
        assert await asyncio.wait_for(reader.readexactly(12), 1.0) == bytes.fromhex(
            "FD F3 FD 00 00 02 91 86 F9 FF 05 FE"
        )
        assert receipt.command == Command.CTRL_STOP


@pytest.mark.asyncio
async def test_invalid_and_deferred_moves_write_nothing():
    async with open_query_peer() as (api, reader, _):
        for value in (None, True, -1, 101):
            with pytest.raises(SdnValidationError, match="percentage"):
                await api.move(MOTOR, value=value)
        with pytest.raises(SdnValidationError, match="do not take a value"):
            await api.move(MOTOR, move_type=MoveType.UP_LIMIT, value=0)
        with pytest.raises(SdnValidationError, match="broadcast"):
            await api.move("0xFFFFFF", value=33)
        for mode in (MoveType.IP, MoveType.PULSES):
            with pytest.raises(SdnValidationError, match="not enabled"):
                await api.move(MOTOR, move_type=mode, value=1)
        with pytest.raises(SdnValidationError, match="PULSES_DOWN.*not enabled"):
            await api.relative_move(MOTOR, value=20)
        for relative_mode in RelativeMoveType:
            with pytest.raises(SdnValidationError, match="not enabled"):
                value = None if relative_mode in (RelativeMoveType.NEXT_IP_DOWN, RelativeMoveType.NEXT_IP_UP) else 20
                await api.relative_move(MOTOR, move_type=relative_mode, value=value)
        with pytest.raises(SdnValidationError, match="preset index"):
            await api.move(MOTOR, move_type=MoveType.IP, value=17)
        with pytest.raises(SdnValidationError, match="relative move value"):
            await api.relative_move(MOTOR, move_type=RelativeMoveType.TIMED_UP, value=0x10000)
        for approval in (
            VerifiedMove(MOTOR + 1, MoveType.PULSES, 20),
            VerifiedMove(MOTOR, RelativeMoveType.PULSES_UP, 20),
            VerifiedMove(MOTOR, MoveType.PULSES, 21),
        ):
            with pytest.raises(SdnValidationError, match="not enabled"):
                await api.move(MOTOR, move_type=MoveType.PULSES, value=20, verified=approval)
        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(reader.read(1), 0.05)


@pytest.mark.asyncio
async def test_wink_sends_one_addressed_frame_with_no_data():
    async with open_query_peer() as (api, reader, _):
        for address in (0, 2, "0xFFFFFF"):
            with pytest.raises(SdnValidationError):
                await api.wink(address)
        receipt = await api.wink("0x067944")
        assert await asyncio.wait_for(reader.readexactly(11), 1.0) == bytes.fromhex(
            "FA F4 FD 00 00 02 BB 86 F9 05 27"
        )
        assert (receipt.motor, receipt.command, receipt.connection_generation) == (
            0x067944, Command.CTRL_WINK, api.connection_generation,
        )
        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(reader.read(1), 0.05)


@pytest.mark.parametrize("status_report, move_args, expected_exit, expected_tx", [
    (STATUS_REPORT, (), 0, b""),
    (STATUS_REPORT, ("--confirm-motion", "--move-percent", "33"), 1, b""),
    (bytes.fromhex("F0 F0 DF 91 86 F9 00 00 01 FF 00 FF FF 07 CD"),
     ("--confirm-motion", "--move-percent", "33"), 0,
     bytes.fromhex("FC F0 FD 00 00 02 91 86 F9 FB DE FF FF 08 D2")),
])
@pytest.mark.asyncio
async def test_cli_is_read_only_unless_approved_and_stopped(status_report, move_args, expected_exit, expected_tx):
    transmitted = asyncio.get_running_loop().create_future()

    async def peer(reader, writer):
        try:
            for reply in (POSITION_REPORT, status_report):
                await reader.readexactly(11)
                writer.write(reply)
                await writer.drain()
            transmitted.set_result(await reader.read())
        finally:
            writer.close()
            await writer.wait_closed()

    async with await asyncio.start_server(peer, "127.0.0.1", 0) as server:
        child = await asyncio.create_subprocess_exec(
            sys.executable, "-m", "scripts.sdn_api", "--address", "127.0.0.1", "--port",
            str(server.sockets[0].getsockname()[1]), "--confirm-legacy-source-unused",
            *move_args,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
        )
        try:
            output, errors = await asyncio.wait_for(child.communicate(), 8.0)
            assert child.returncode == expected_exit, (output, errors)
            assert await asyncio.wait_for(transmitted, 1.0) == expected_tx
        finally:
            if child.returncode is None:
                child.kill()
                await child.wait()


@pytest.mark.asyncio
async def test_position_and_status_over_loopback():
    async with open_query_peer() as (api, reader, writer):
        events = api.subscribe_events()
        position_query = asyncio.create_task(api.get_position("0x6796e", timeout=2.0))
        status_query = asyncio.create_task(api.get_status(MOTOR, timeout=2.0))
        try:
            assert await asyncio.wait_for(reader.readexactly(11), 1.0) == POSITION_REQUEST
            writer.write(UNSUPPORTED_NODE_FRAME)
            await writer.drain()
            raw_event = await asyncio.wait_for(events.get(), 1.0)
            assert isinstance(raw_event, SdnFrameEvent)
            assert raw_event.frame.raw == UNSUPPORTED_NODE_FRAME
            assert raw_event.frame.source_address is None and raw_event.frame.destination_address is None
            assert not position_query.done()

            writer.write(OTHER_MOTOR)
            await writer.drain()
            unsolicited = await read_feedback(events)
            assert unsolicited.source == "unsolicited"
            assert unsolicited.address == 0x06796F
            assert not position_query.done()

            writer.write(POSITION_REPORT[:6])
            await writer.drain()
            writer.write(POSITION_REPORT[6:])
            await writer.drain()
            position = await position_query
            assert position.address == MOTOR
            assert (position.pulse_count, position.position_percent, position.ip_index) == (0x0BAE, 99, 16)
            assert position.source == "query"
            raw_event = await asyncio.wait_for(events.get(), 1.0)
            assert isinstance(raw_event, SdnFrameEvent)
            assert raw_event.frame.destination_address == 0x000001
            assert (await read_feedback(events)).identity == position.identity

            assert await asyncio.wait_for(reader.readexactly(11), 1.0) == STATUS_REQUEST
            writer.write(STATUS_REPORT)
            await writer.drain()
            status = await status_query
            assert status.address == MOTOR
            assert (status.motor_status, status.direction, status.command_source) == ("blocked", "unknown", "internal")
            assert status.source == "query"
            assert status.connection_generation == position.connection_generation
            assert status.frame_sequence > position.frame_sequence
        finally:
            for query in (position_query, status_query):
                if not query.done():
                    query.cancel()
                    with suppress(asyncio.CancelledError):
                        await query
            api.unsubscribe_events(events)
    assert not api.connected


@pytest.mark.asyncio
async def test_timeout_discards_late_reply_and_next_query_recovers():
    async with open_query_peer() as (api, reader, writer):
        events = api.subscribe_events()
        for timeout in (0.0, float("inf"), float("nan"), True):
            with pytest.raises(SdnValidationError, match="timeout"):
                await api.get_position(MOTOR, timeout=timeout)
        with pytest.raises(SdnTimeoutError, match="06796E"):
            await api.get_position(MOTOR, timeout=0.03)
        assert await asyncio.wait_for(reader.readexactly(11), 1.0) == POSITION_REQUEST

        writer.write(POSITION_REPORT)
        await writer.drain()
        assert (await read_feedback(events)).source == "unsolicited"

        retry = asyncio.create_task(api.get_position(MOTOR, timeout=2.0))
        try:
            assert await asyncio.wait_for(reader.readexactly(11), 1.0) == POSITION_REQUEST
            writer.write(POSITION_REPORT)
            await writer.drain()
            assert (await retry).source == "query"
        finally:
            if not retry.done():
                retry.cancel()
                with suppress(asyncio.CancelledError):
                    await retry
            api.unsubscribe_events(events)


@pytest.mark.asyncio
async def test_gateway_eof_fails_pending_query_instead_of_waiting_for_reply_timeout():
    async with open_query_peer() as (api, reader, writer):
        query = asyncio.create_task(api.get_status(MOTOR, timeout=2.0))
        try:
            assert await asyncio.wait_for(reader.readexactly(11), 1.0) == STATUS_REQUEST
            writer.close()
            await writer.wait_closed()
            with pytest.raises(SdnTransportError, match="link lost"):
                await asyncio.wait_for(query, 1.0)
            assert not api.connected
        finally:
            if not query.done():
                query.cancel()
                with suppress(asyncio.CancelledError):
                    await query


def test_parser_recovers_after_corruption_at_every_report_split():
    corrupt = POSITION_REPORT[:-1] + bytes([POSITION_REPORT[-1] ^ 1])
    for split in range(1, len(POSITION_REPORT)):
        api = SdnApi("127.0.0.1", 2000)
        assert not api.feed_received_data(corrupt + POSITION_REPORT[:split])
        frames = api.feed_received_data(POSITION_REPORT[split:] + STATUS_REPORT)
        assert [frame.raw for frame in frames] == [POSITION_REPORT, STATUS_REPORT]
