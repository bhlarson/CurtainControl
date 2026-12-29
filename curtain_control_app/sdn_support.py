"""Clock and protocol contracts shared by the SDN codec and simulator."""
from __future__ import annotations

import asyncio
import time
from datetime import datetime, timezone
from typing import Awaitable, Protocol, Sequence, TypeVar


Result = TypeVar("Result")


class Clock(Protocol):
    def now(self) -> datetime: ...

    def monotonic(self) -> float: ...

    async def sleep(self, delay: float) -> None: ...

    async def wait_for(self, awaitable: Awaitable[Result], timeout: float) -> Result: ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(timezone.utc)

    def monotonic(self) -> float:
        return time.monotonic()

    async def sleep(self, delay: float) -> None:
        await asyncio.sleep(delay)

    async def wait_for(self, awaitable: Awaitable[Result], timeout: float) -> Result:
        return await asyncio.wait_for(awaitable, timeout)


class SdnError(Exception):
    pass


class SdnValidationError(SdnError):
    pass


class SdnFrameError(SdnError):
    pass


class SdnTimeoutError(SdnError):
    pass


class SdnTransportError(SdnError):
    pass


class MovementMember(Protocol):
    @property
    def address(self) -> int: ...


class MovementCapabilities(Protocol):
    @property
    def limits(self) -> bool: ...

    @property
    def percent(self) -> bool: ...

    @property
    def group_command(self) -> bool: ...


class MovementRequest(Protocol):
    @property
    def action(self) -> str: ...

    @property
    def mode(self) -> str: ...

    @property
    def percent(self) -> int | None: ...

    @property
    def group_address(self) -> int | None: ...

    @property
    def members(self) -> Sequence[MovementMember]: ...

    @property
    def capabilities(self) -> MovementCapabilities: ...