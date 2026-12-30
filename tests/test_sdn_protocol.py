"""Milestone 2 query checks using independent frames and a loopback byte peer."""
import asyncio
from contextlib import asynccontextmanager, suppress

import pytest

from curtain_control_app.sdn_api import (
    Command,
    SdnApi,
    SdnFeedbackEvent,
    SdnTimeoutError,
    SdnTransportError,
    SdnValidationError,
    build_query,
)


MOTOR = 0x06796E
POSITION_REQUEST = bytes.fromhex("F3 F4 FD 00 00 01 91 86 F9 04 F5")
STATUS_REQUEST = bytes.fromhex("F1 F4 FD 00 00 01 91 86 F9 04 F3")
POSITION_REPORT = bytes.fromhex("F2 EF DF 91 86 F9 00 00 01 51 F4 9C 00 EF 07 A1")
OTHER_DESTINATION = bytes.fromhex("F2 EF DF 91 86 F9 00 00 02 51 F4 9C 00 EF 07 A2")
STATUS_REPORT = bytes.fromhex("F0 F0 DF 91 86 F9 00 00 01 FD 00 FF FF 07 CB")


def test_query_address_encoding():
    fixture = bytes.fromhex("F3 F4 FD 00 00 A5 F8 A0 F9 06 1A")
    for address in ("0x65f07", 417543):
        assert build_query(Command.GET_MOTOR_POSITION, address, 0xA5) == fixture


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
async def test_position_and_status_over_loopback():
    async with open_query_peer() as (api, reader, writer):
        events = api.subscribe_events()
        position_query = asyncio.create_task(api.get_position("0x6796e", timeout=2.0))
        status_query = asyncio.create_task(api.get_status(MOTOR, timeout=2.0))
        try:
            assert await asyncio.wait_for(reader.readexactly(11), 1.0) == POSITION_REQUEST
            writer.write(OTHER_DESTINATION)
            await writer.drain()
            unsolicited = await read_feedback(events)
            assert unsolicited.source == "unsolicited"
            assert not position_query.done()

            writer.write(POSITION_REPORT[:6])
            await writer.drain()
            writer.write(POSITION_REPORT[6:])
            await writer.drain()
            position = await position_query
            assert position.address == MOTOR
            assert (position.pulse_count, position.position_percent, position.ip_index) == (0x0BAE, 99, 16)
            assert position.source == "query"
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
