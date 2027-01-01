"""SDN protocol codec and API. Frame layout follows JavaScript `SomfyMsg` (spec: compatibility controls)."""
from __future__ import annotations

import asyncio
import heapq
import itertools
import math
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import IntEnum
from typing import AsyncIterator, Callable, Literal, Optional, Union

from pydantic import (BaseModel, ConfigDict, Field, field_serializer, field_validator,
                      model_validator)

from .sdn_support import (Clock, MovementRequest, SdnError, SdnFrameError, SdnTimeoutError,
                          SdnTransportError, SdnValidationError, SystemClock)
from .tcp_backend import TcpByteBackend

MSG_OVERHEAD = 11
MAX_FRAME_LENGTH = 32
MAX_DATA_LENGTH = MAX_FRAME_LENGTH - MSG_OVERHEAD
MAX_ADDRESS = 0xFFFFFF
CONTROLLER_ADDRESS = 0x000002
ACK_MASK, EXT_MASK, LEN_MASK = 0x80, 0x40, 0x3F  # assumption recorded in implementation report
REQUEST_NODE_TYPE = 0x02  # JavaScript ST30 device byte (master -> ST30)
REPLY_NODE_TYPE = 0x20  # ST30 -> master (high nibble source type)


class Command(IntEnum):
    CTRL_MOVE = 0x01
    CTRL_STOP = 0x02
    CTRL_MOVETO = 0x03
    CTRL_MOVEOF = 0x04
    CTRL_WINK = 0x05
    GET_MOTOR_POSITION = 0x0C
    POST_MOTOR_POSITION = 0x0D
    GET_MOTOR_STATUS = 0x0E
    POST_MOTOR_STATUS = 0x0F
    NACK = 0x6F
    ACK = 0x7F


class MomentaryMoveType(IntEnum):
    DOWN_DIRECTION = 0x00
    UP_DIRECTION = 0x01
    CANCEL_ADJUSTEMENT = 0x02

class MomentaryMoveSpeed(IntEnum):
    USE_UP_SPEED = 0x00
    USE_DOWN_SPEED = 0x01
    USE_SLOW_SPEED = 0x02

class MoveType(IntEnum):
    DOWN_LIMIT = 0x00
    UP_LIMIT = 0x01
    IP = 0x02
    PULSES = 0x03
    PERCENT = 0x04


class RelativeMoveType(IntEnum):
    NEXT_IP_DOWN = 0x00
    NEXT_IP_UP = 0x01
    PULSES_DOWN = 0x02
    PULSES_UP = 0x03
    TIMED_DOWN = 0x04
    TIMED_UP = 0x05


@dataclass(frozen=True)
class DispatchReceipt:
    motor: int
    command: Command
    connection_generation: int


@dataclass(frozen=True)
class VerifiedMove:
    """One motor/mode/value reviewed against the device profile and approved travel."""

    motor: int
    move_type: MoveType | RelativeMoveType
    value: int | None = None


def _require_verified_move(motor: int, move_type: MoveType | RelativeMoveType,
                           value: int | None, verified: VerifiedMove | None) -> None:
    if (verified is None or verified.motor != motor or verified.move_type is not move_type
            or verified.value != value):
        raise SdnValidationError(f"{move_type.name} is not enabled without a verified move for this motor and value")


STATUS_NAMES = {0: "stopped", 1: "running", 2: "blocked", 3: "locked"}
DIRECTION_NAMES = {0: "down", 1: "up", 0xFF: "unknown"}
SOURCE_NAMES = {0: "internal", 1: "network", 2: "local_ui"}
# Cause codes are provisional (spec names them without values); unknown values are retained numerically.
CAUSE_NAMES = {0x01: "target_reached", 0x02: "explicit_command", 0x03: "wink",
               0x11: "obstacle", 0x12: "over_current", 0x13: "thermal", 0x31: "timeout"}


def _check_u24(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise SdnValidationError(f"{name} must be an integer")
    if not 0 <= value <= MAX_ADDRESS:
        raise SdnValidationError(f"{name} must be in 0..0xFFFFFF")
    return value


def sdn_msg(source_address: int, destination_address: int, command: int,
            message_data: bytes | bytearray | memoryview = b"") -> bytes:
    """Compatibility entry point for the canonical outbound encoder."""
    return SdnApi.somfy_msg(source_address, destination_address, command, message_data)

def move_momentary_data(direction: MomentaryMoveType, duration: int, speed: MomentaryMoveSpeed) -> bytes:
    return bytes((int(direction), duration & 0xFF, int(speed)))

def move_data(move: MoveType | RelativeMoveType, value: int = 0) -> bytes:
    return bytes((int(move), value & 0xFF, (value >> 8) & 0xFF, 0x00))

def _encode_move_data(move_type: MoveType | RelativeMoveType, value: int | None) -> bytes:
    if isinstance(move_type, MoveType):
        if move_type in (MoveType.DOWN_LIMIT, MoveType.UP_LIMIT):
            if value is not None:
                raise SdnValidationError("limit moves do not take a value")
            return move_data(move_type)
        if move_type == MoveType.PERCENT:
            low, high, label = 0, 100, "percentage"
        elif move_type == MoveType.IP:
            low, high, label = 1, 16, "preset index"
        else:
            low, high, label = 0, 0xFFFF, "absolute pulse position"
    elif move_type in (RelativeMoveType.NEXT_IP_DOWN, RelativeMoveType.NEXT_IP_UP):
        if value is not None:
            raise SdnValidationError("next-IP moves do not take a value")
        return move_data(move_type)
    else:
        low, high, label = 1, 0xFFFF, "relative move value"
    if type(value) is not int or not low <= value <= high:
        raise SdnValidationError(f"{label} must be an integer in {low}..{high}")
    return move_data(move_type, value)


STOP_DATA = b"\x00"


def encode_requests(request: MovementRequest, controller_address: int = CONTROLLER_ADDRESS) -> list[bytes]:
    """Frames for every wire destination in the request (one group frame, or one per member)."""
    caps = request.capabilities
    if request.action == "stop":
        command, data = Command.CTRL_STOP, STOP_DATA
    else:
        command = Command.CTRL_MOVETO
        if request.mode == "up_limit":
            data = move_data(MoveType.UP_LIMIT)
        elif request.mode == "down_limit":
            data = move_data(MoveType.DOWN_LIMIT)
        elif request.mode == "percent":
            data = move_data(MoveType.PERCENT, request.percent or 0)
        else:  # pragma: no cover - guarded by the model validator
            raise SdnValidationError("unsupported movement mode")
        if request.mode in ("up_limit", "down_limit") and not caps.limits:
            raise SdnValidationError("limit movement is not supported by this motor")
        if request.mode == "percent" and not caps.percent:
            raise SdnValidationError("percentage movement is not supported by this motor")
    if request.group_address is not None:
        if not caps.group_command:
            raise SdnValidationError("group command is not supported")
        return [SdnApi.somfy_msg(request.group_address, 0, command, data)]
    return [SdnApi.somfy_msg(controller_address, member.address, command, data) for member in request.members]


def encode_request(request: MovementRequest, controller_address: int = CONTROLLER_ADDRESS) -> bytes:
    frames = encode_requests(request, controller_address)
    if len(frames) != 1:
        raise SdnValidationError("request addresses more than one wire destination")
    return frames[0]


def _motor_address(address: int | str) -> int:
    if isinstance(address, str):
        if re.fullmatch(r"0x[0-9a-fA-F]{1,6}", address) is None:
            raise SdnValidationError("address must be 0x followed by 1 to 6 hexadecimal digits")
        address = int(address, 16)
    addr = _check_u24(address, "address")
    if addr in (0, MAX_ADDRESS):
        raise SdnValidationError("a motor address cannot be zero or broadcast")
    return addr


def build_query(command: Command, address: int | str, controller_address: int = CONTROLLER_ADDRESS) -> bytes:
    if command not in (Command.GET_MOTOR_POSITION, Command.GET_MOTOR_STATUS):
        raise SdnValidationError("unsupported query")
    return SdnApi.somfy_msg(controller_address, _motor_address(address), command, b"")


def _decode_fields(raw: bytes) -> dict:
    size = len(raw)
    if not MSG_OVERHEAD <= size <= MAX_FRAME_LENGTH:
        raise SdnFrameError("frame length out of range")
    length_byte = ~raw[1] & 0xFF
    if length_byte & EXT_MASK:
        raise SdnFrameError("reserved EXT flag is set")
    if length_byte & LEN_MASK != size:
        raise SdnFrameError("declared length does not match frame size")
    node_byte = ~raw[2] & 0xFF
    checksum = (raw[size - 2] << 8) | raw[size - 1]
    if sum(raw[: size - 2]) & 0xFFFF != checksum:
        raise SdnFrameError("checksum mismatch")
    if node_byte == REPLY_NODE_TYPE:
        # Captured ST30 replies swap the request's two encoded address fields.
        source = int.from_bytes(raw[3:6], "little") ^ MAX_ADDRESS
        destination = int.from_bytes(raw[6:9], "big")
    elif node_byte == REQUEST_NODE_TYPE:
        source = int.from_bytes(raw[3:6], "big")
        destination = int.from_bytes(raw[6:9], "little") ^ MAX_ADDRESS
    else:
        source = destination = None
    return {
        "command": ~raw[0] & 0xFF,
        "ack_requested": bool(length_byte & ACK_MASK),
        "node_type": node_byte,
        "source_address": source,
        "destination_address": destination,
        "payload": bytes(~b & 0xFF for b in raw[9 : size - 2]),
        "checksum": checksum,
    }


class SdnFrame(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    raw: bytes
    command: int = Field(ge=0, le=0xFF)
    ack_requested: bool = False
    node_type: int = Field(ge=0, le=0xFF)
    source_address: int | None = Field(ge=0, le=MAX_ADDRESS)
    destination_address: int | None = Field(ge=0, le=MAX_ADDRESS)
    payload: bytes
    checksum: int = Field(ge=0, le=0xFFFF)
    received_at: datetime
    received_monotonic: float = 0.0

    @field_validator("raw", "payload", mode="before")
    @classmethod
    def _from_hex(cls, value: object) -> object:
        if isinstance(value, str):
            try:
                return bytes.fromhex(value)
            except ValueError:
                raise ValueError("invalid hexadecimal bytes") from None
        return value

    @field_validator("received_at")
    @classmethod
    def _aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("timestamps must be timezone-aware")
        return value

    @field_serializer("raw", "payload")
    def _to_hex(self, value: bytes) -> str:
        return value.hex()

    @model_validator(mode="after")
    def _agree(self) -> "SdnFrame":
        try:
            fields = _decode_fields(self.raw)
        except SdnFrameError as error:
            raise ValueError(str(error)) from None
        for name, expected in fields.items():
            if getattr(self, name) != expected:
                raise ValueError(f"field {name} disagrees with raw bytes")
        return self

    @property
    def command_name(self) -> Optional[str]:
        try:
            return Command(self.command).name
        except ValueError:
            return None


def decode_frame(raw: bytes, received_at: Optional[datetime] = None, received_monotonic: float = 0.0) -> SdnFrame:
    """Validate one complete frame; raises SdnFrameError for any defect."""
    raw = bytes(raw)
    fields = _decode_fields(raw)
    return SdnFrame(raw=raw, received_at=received_at or datetime.now(timezone.utc),
                    received_monotonic=received_monotonic, **fields)


class FrameParser:
    """Bounded incremental framer: fragments, coalescing, noise, bad frames, and stale partials."""

    def __init__(self, clock: Optional[Clock] = None, max_buffer: int = 4096,
                 incomplete_expiry: float = 1.0) -> None:
        self._clock = clock or SystemClock()
        self._max = max_buffer
        self._expiry = incomplete_expiry
        self._buffer = bytearray()
        self._incomplete_since: Optional[float] = None
        self.dropped_bytes = 0
        self.rejected_frames = 0

    @property
    def buffered(self) -> bytes:
        return bytes(self._buffer)

    def feed(self, data: bytes) -> list[SdnFrame]:
        now = self._clock.monotonic()
        if self._buffer and self._incomplete_since is not None and now - self._incomplete_since > self._expiry:
            self.dropped_bytes += len(self._buffer)
            self._buffer.clear()
            self._incomplete_since = None
        self._buffer += data
        if len(self._buffer) > self._max:
            excess = len(self._buffer) - self._max
            del self._buffer[:excess]
            self.dropped_bytes += excess
        frames: list[SdnFrame] = []
        buf = self._buffer
        pos = 0
        while pos < len(buf):
            if len(buf) - pos < 3:
                break
            length_byte = ~buf[pos + 1] & 0xFF
            length = length_byte & LEN_MASK
            if length_byte & EXT_MASK or not MSG_OVERHEAD <= length <= MAX_FRAME_LENGTH:
                pos += 1
                continue
            if len(buf) - pos < length:
                break
            try:
                frames.append(decode_frame(bytes(buf[pos : pos + length]), self._clock.now(), now))
            except SdnFrameError:
                self.rejected_frames += 1
                pos += 1
                continue
            pos += length
        if pos:
            self.dropped_bytes += pos - sum(len(f.raw) for f in frames)
            del buf[:pos]
        if buf:
            if self._incomplete_since is None or frames:
                self._incomplete_since = now
        else:
            self._incomplete_since = None
        return frames


class MotorFeedback(BaseModel):
    """Decoded observation with receipt identity (spec: preserved across the protocol boundary)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    address: int = Field(ge=1, le=MAX_ADDRESS)
    kind: Literal["position", "status"]
    position_percent: Optional[int] = Field(None, ge=0, le=100)
    pulse_count: Optional[int] = Field(None, ge=0, le=0xFFFF)
    ip_index: Optional[int] = Field(None, ge=0, le=0xFF)
    motor_status: Optional[Literal["stopped", "running", "blocked", "locked"]] = None
    direction: Optional[Literal["down", "up", "unknown"]] = None
    command_source: Optional[Literal["internal", "network", "local_ui"]] = None
    cause_code: Optional[int] = Field(None, ge=0, le=0xFF)
    cause: Optional[str] = None
    received_at: datetime
    received_monotonic: float = Field(ge=0)
    source: Literal["query", "unsolicited"]
    connection_generation: int = Field(ge=1)
    frame_sequence: int = Field(ge=1)

    @field_validator("received_at")
    @classmethod
    def _aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("timestamps must be timezone-aware")
        return value

    @model_validator(mode="after")
    def _consistent(self) -> "MotorFeedback":
        if self.kind == "position" and (self.position_percent is None or self.motor_status is not None):
            raise ValueError("position feedback requires a percentage and no status fields")
        if self.kind == "status" and (self.motor_status is None or self.position_percent is not None):
            raise ValueError("status feedback requires status fields and no percentage")
        return self

    @property
    def identity(self) -> tuple[int, int]:
        return (self.connection_generation, self.frame_sequence)


def decode_feedback(frame: SdnFrame, *, source: Literal["query", "unsolicited"],
                    connection_generation: int, frame_sequence: int) -> Optional[MotorFeedback]:
    """Decode a supported position/status report; other frames yield None. Invalid payloads raise SdnFrameError."""
    if frame.node_type != REPLY_NODE_TYPE or frame.source_address is None:
        return None
    common = dict(address=frame.source_address, received_at=frame.received_at,
                  received_monotonic=frame.received_monotonic, source=source,
                  connection_generation=connection_generation, frame_sequence=frame_sequence)
    data = frame.payload
    try:
        if frame.command == Command.POST_MOTOR_POSITION:
            if len(data) < 5:
                raise SdnFrameError("position report too short")
            percent = data[2]
            if percent > 100:
                raise SdnFrameError("position percentage out of range")
            return MotorFeedback(kind="position", position_percent=percent,
                                 pulse_count=data[0] | (data[1] << 8), ip_index=data[4], **common)
        if frame.command == Command.POST_MOTOR_STATUS:
            if len(data) < 4:
                raise SdnFrameError("status report too short")
            status, direction, command_source, cause = data[0], data[1], data[2], data[3]
            if status not in STATUS_NAMES or direction not in DIRECTION_NAMES or command_source not in SOURCE_NAMES:
                raise SdnFrameError("unsupported status values")
            return MotorFeedback(kind="status", motor_status=STATUS_NAMES[status],
                                 direction=DIRECTION_NAMES[direction],
                                 command_source=SOURCE_NAMES[command_source], cause_code=cause,
                                 cause=CAUSE_NAMES.get(cause), **common)
    except ValueError as error:
        raise SdnFrameError(str(error)) from None
    return None


@dataclass(frozen=True)
class SdnFrameEvent:
    frame: SdnFrame


@dataclass(frozen=True)
class SdnFeedbackEvent:
    feedback: MotorFeedback


@dataclass(frozen=True)
class SdnLinkEvent:
    state: Literal["connected", "disconnected"]
    generation: int
    reason: Optional[str] = None


SdnEvent = Union[SdnFrameEvent, SdnFeedbackEvent, SdnLinkEvent]
PRIORITY_CONTROL, PRIORITY_QUERY = 0, 1


@dataclass
class _Waiter:
    expected: int
    address: int
    generation: int
    future: "asyncio.Future[MotorFeedback]"


class SdnApi:
    """Owns a ser2net session, SDN encoding, bus arbitration, and reply matching."""

    SdnMsg = staticmethod(sdn_msg)
    decode_frame = staticmethod(decode_frame)
    encode_request = staticmethod(encode_request)

    @staticmethod
    def compute_checksum(frame: bytes) -> int:
        """Return the computed checksum for the given frame."""
        return sum(frame[: len(frame) - 2]) & 0xFFFF

    @staticmethod
    def somfy_msg(src_addr: int, dest_addr: int, cmd: int,
                  msg_data: bytes | bytearray | memoryview = b"") -> bytes:
        """Encode one validated request in the JavaScript SomfyMsg wire format."""
        source = _check_u24(src_addr, "source_address")
        destination = _check_u24(dest_addr, "destination_address")
        if isinstance(cmd, bool) or not isinstance(cmd, int):
            raise SdnValidationError("command must be an integer")
        try:
            Command(cmd)
        except ValueError:
            raise SdnValidationError("unsupported command identifier") from None
        if not isinstance(msg_data, (bytes, bytearray, memoryview)):
            raise SdnValidationError("message_data must be bytes-like")
        data = bytes(msg_data)
        if len(data) > MAX_DATA_LENGTH:
            raise SdnValidationError("message_data exceeds 21 bytes")

        length = MSG_OVERHEAD + len(data)
        frame = bytearray(length)

        # Header
        frame[0] = ~cmd & 0xFF
        frame[1] = ~length & 0xFF
        frame[2] = ~REQUEST_NODE_TYPE & 0xFF

        # Addresses
        frame[3:6] = bytes(~b & 0xFF for b in src_addr.to_bytes(3, "little"))
        frame[6:9] = bytes(~b & 0xFF for b in destination.to_bytes(3, "little"))

        # Data
        for index, byte in enumerate(data):
            frame[9 + index] = ~byte & 0xFF

        # Checksum
        checksum = sum(frame[: length - 2]) & 0xFFFF
        frame[length - 2] = checksum >> 8
        frame[length - 1] = checksum & 0xFF
        return bytes(frame)

    def __init__(self, address: str = "192.168.1.89", port: int = 2000) -> None:
        self._backend = TcpByteBackend(address, port)
        self._min_interval = 0.1
        self._parser = FrameParser()
        self._generation = 0
        self._frame_seq = 0
        self._connected = False
        self._receive_task: Optional[asyncio.Task[None]] = None
        self._waiter: Optional[_Waiter] = None
        self._bus_busy = False
        self._bus_waiters: list[tuple[int, int, asyncio.Future[None]]] = []
        self._bus_seq = itertools.count()
        self._last_activity = float("-inf")
        self._subscribers: list[asyncio.Queue[SdnEvent]] = []

    # ---- properties
    @property
    def connection_generation(self) -> int:
        return self._generation

    @property
    def connected(self) -> bool:
        return self._connected

    # ---- lifecycle
    async def start(self) -> None:
        if self._receive_task is not None and self._connected:
            return
        try:
            await self._backend.open()
        except SdnTransportError:
            raise
        except Exception as error:
            raise SdnTransportError(f"backend open failed: {type(error).__name__}") from None
        self._generation += 1
        self._connected = True
        self._parser = FrameParser()
        self._receive_task = asyncio.ensure_future(self._receive_loop(self._generation))
        self._emit(SdnLinkEvent("connected", self._generation))

    async def close(self) -> None:
        task, self._receive_task = self._receive_task, None
        self._connected = False
        if task is not None:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        waiter = self._waiter
        if waiter is not None and not waiter.future.done():
            waiter.future.set_exception(SdnTransportError("SDN link closed"))
        await self._backend.close()

    async def reconnect(self) -> None:
        await self.close()
        await self.start()

    # ---- event stream
    def subscribe_events(self, maxsize: int = 256) -> "asyncio.Queue[SdnEvent]":
        queue: asyncio.Queue[SdnEvent] = asyncio.Queue(maxsize)
        self._subscribers.append(queue)
        return queue

    def unsubscribe_events(self, queue: "asyncio.Queue[SdnEvent]") -> None:
        if queue in self._subscribers:
            self._subscribers.remove(queue)

    async def received_frames(self) -> AsyncIterator[SdnEvent]:
        queue = self.subscribe_events()
        try:
            while True:
                yield await queue.get()
        finally:
            self.unsubscribe_events(queue)

    def _emit(self, event: SdnEvent) -> None:
        for queue in list(self._subscribers):
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                continue

    def feed_received_data(self, data: bytes) -> list[SdnFrame]:
        return self._parser.feed(data)

    # ---- receive path
    async def _receive_loop(self, generation: int) -> None:
        try:
            while True:
                chunk = await self._backend.read()
                self._last_activity = time.monotonic()
                for frame in self.feed_received_data(chunk):
                    self._on_frame(frame)
        except asyncio.CancelledError:
            raise
        except Exception as error:
            self._handle_disconnect(generation, error)

    def _on_frame(self, frame: SdnFrame) -> None:
        self._frame_seq += 1
        sequence = self._frame_seq
        waiter = self._waiter
        matched = (waiter is not None and not waiter.future.done() and frame.command == waiter.expected
                   and frame.source_address == waiter.address and frame.node_type == REPLY_NODE_TYPE
                   and waiter.generation == self._generation)
        try:
            feedback = decode_feedback(frame, source="query" if matched else "unsolicited",
                                       connection_generation=self._generation, frame_sequence=sequence)
        except SdnFrameError:
            feedback = None
        self._emit(SdnFrameEvent(frame))
        if feedback is None:
            return
        if matched and waiter is not None:
            waiter.future.set_result(feedback)
        self._emit(SdnFeedbackEvent(feedback))

    def _handle_disconnect(self, generation: int, error: BaseException) -> None:
        if generation != self._generation or not self._connected:
            return
        self._connected = False
        reason = f"{type(error).__name__}"
        waiter = self._waiter
        if waiter is not None and not waiter.future.done():
            waiter.future.set_exception(SdnTransportError(f"SDN link lost: {reason}"))
        self._emit(SdnLinkEvent("disconnected", generation, reason))

    # ---- bus arbitration and transmit path
    async def _acquire_bus(self, priority: int) -> None:
        if not self._bus_busy:
            self._bus_busy = True
            return
        future: asyncio.Future[None] = asyncio.get_running_loop().create_future()
        heapq.heappush(self._bus_waiters, (priority, next(self._bus_seq), future))
        try:
            await future
        except asyncio.CancelledError:
            if future.done() and not future.cancelled():
                self._release_bus()
            raise

    def _release_bus(self) -> None:
        while self._bus_waiters:
            _, _, future = heapq.heappop(self._bus_waiters)
            if not future.done():
                future.set_result(None)
                return
        self._bus_busy = False

    def _require_connected(self) -> None:
        if not self._connected:
            raise SdnTransportError("SDN link is not connected")

    async def _wait_for_idle(self, generation: int) -> None:
        while True:
            self._require_connected()
            if generation != self._generation:
                raise SdnTransportError("SDN connection changed before transmission")
            wait = self._last_activity + self._min_interval - time.monotonic()
            if wait <= 0:
                return
            await asyncio.sleep(wait)

    async def _transmit(self, frame: bytes, guard: Optional[Callable[[], bool]] = None) -> bool:
        if guard is not None and not guard():
            return False
        generation = self._generation
        try:
            await self._backend.write(frame)
        except Exception as error:
            self._handle_disconnect(generation, error)
            if isinstance(error, SdnTransportError):
                raise
            raise SdnTransportError(f"backend write failed: {type(error).__name__}") from None
        self._last_activity = time.monotonic()
        return True

    async def send(self, request: MovementRequest, guard: Optional[Callable[[], bool]] = None,
                   on_sent: Optional[Callable[[], None]] = None) -> bool:
        """Write the request's frames. `guard` is rechecked on the bus right before each write (False vetoes
        remaining writes); `on_sent` runs synchronously after each completed write. Returns True if any frame was written."""
        return await self._send_frames(encode_requests(request), guard, on_sent)

    async def _send_frames(self, frames: list[bytes], guard: Optional[Callable[[], bool]] = None,
                           on_sent: Optional[Callable[[], None]] = None) -> bool:
        self._require_connected()
        generation = self._generation
        await self._acquire_bus(PRIORITY_CONTROL)
        sent = False
        try:
            for frame in frames:
                await self._wait_for_idle(generation)
                if not await self._transmit(frame, guard):
                    break
                sent = True
                if on_sent is not None:
                    on_sent()
        finally:
            self._release_bus()
        return sent

    async def _dispatch_frame(self, motor: int, command: Command, frame: bytes) -> DispatchReceipt:
        generation = self._generation
        await self._send_frames([frame])
        return DispatchReceipt(motor, command, generation)

    async def _dispatch_motor(self, motor: int, command: Command, data: bytes) -> DispatchReceipt:
        frame = SdnApi.somfy_msg(CONTROLLER_ADDRESS, motor, command, data)
        return await self._dispatch_frame(motor, command, frame)

    async def move_momentary(self, target: int | str, 
                             direction: MomentaryMoveType = MomentaryMoveType.DOWN_DIRECTION,
                             duration: int = 100, # 10* milliseconds
                             speed: MomentaryMoveSpeed = MomentaryMoveSpeed.USE_UP_SPEED) -> DispatchReceipt:
        motor = _motor_address(target)
        data = move_momentary_data(direction, duration, speed)
        frame = SdnApi.somfy_msg(CONTROLLER_ADDRESS, motor, Command.CTRL_MOVE, data)
        return await self._dispatch_frame(motor, Command.CTRL_MOVE, frame)

    async def move(self, target: int | str, 
                   move_type: MoveType = MoveType.PULSES,
                   value: int = 0) -> DispatchReceipt:
        motor = _motor_address(target)
        if not isinstance(move_type, MoveType):
            raise SdnValidationError("move_type must be a MoveType")
        data = move_data(move_type, value)
        frame = SdnApi.somfy_msg(CONTROLLER_ADDRESS, motor, Command.CTRL_MOVETO, data)
        return await self._dispatch_frame(motor, Command.CTRL_MOVETO, frame)

    async def relative_move(self, target: int | str, *,
                            move_type: RelativeMoveType = RelativeMoveType.PULSES_DOWN,
                            value: int | None = None, verified: VerifiedMove | None = None) -> DispatchReceipt:
        motor = _motor_address(target)
        if not isinstance(move_type, RelativeMoveType):
            raise SdnValidationError("move_type must be a RelativeMoveType")
        data = _encode_move_data(move_type, value)

        return await self._dispatch_motor(motor, Command.CTRL_MOVEOF, data)

    async def stop(self, target: int | str) -> DispatchReceipt:
        return await self._dispatch_motor(_motor_address(target), Command.CTRL_STOP, STOP_DATA)

    async def wink(self, motor: int | str) -> DispatchReceipt:
        """Dispatch physical identification for one approved ST30 motor."""
        address = _motor_address(motor)
        frame = SdnApi.somfy_msg(CONTROLLER_ADDRESS, address, Command.CTRL_WINK, b"")
        return await self._dispatch_frame(address, Command.CTRL_WINK, frame)

    async def _query(self, command: Command, expected: Command, address: int | str, timeout: float) -> MotorFeedback:
        motor = _motor_address(address)
        frame = build_query(command, motor)
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 < timeout < math.inf:
            raise SdnValidationError("timeout must be positive and finite")
        self._require_connected()
        generation = self._generation
        await self._acquire_bus(PRIORITY_QUERY)
        try:
            await self._wait_for_idle(generation)
            future: asyncio.Future[MotorFeedback] = asyncio.get_running_loop().create_future()
            self._waiter = _Waiter(int(expected), motor, generation, future)
            try:
                await self._transmit(frame)
                try:
                    return await asyncio.wait_for(future, timeout)
                except asyncio.TimeoutError:
                    await asyncio.sleep(self._min_interval)  # quiesce before the next query
                    raise SdnTimeoutError(f"no reply from motor 0x{motor:06X}") from None
            finally:
                self._waiter = None
                if not future.done():
                    future.cancel()
                elif not future.cancelled():
                    future.exception()
        finally:
            self._release_bus()

    async def get_position(self, address: int | str, timeout: float) -> MotorFeedback:
        return await self._query(Command.GET_MOTOR_POSITION, Command.POST_MOTOR_POSITION, address, timeout)

    async def get_status(self, address: int | str, timeout: float) -> MotorFeedback:
        return await self._query(Command.GET_MOTOR_STATUS, Command.POST_MOTOR_STATUS, address, timeout)
