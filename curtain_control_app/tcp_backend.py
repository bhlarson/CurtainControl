"""Raw asyncio TCP transport for a configured ser2net gateway."""
from __future__ import annotations

import asyncio
import math

from .sdn_support import SdnTransportError, SdnValidationError


class TcpByteBackend:
    def __init__(
        self, host: str, port: int, connect_timeout: float = 2.0,
        write_timeout: float = 1.0, close_timeout: float = 1.0,
    ) -> None:
        if not isinstance(host, str) or not host or host != host.strip():
            raise SdnValidationError("gateway host must be explicit")
        if type(port) is not int or not 1 <= port <= 65535:
            raise SdnValidationError("gateway port must be an integer in 1..65535")
        for timeout in (connect_timeout, write_timeout, close_timeout):
            if type(timeout) not in (int, float) or not 0 < timeout < math.inf:
                raise SdnValidationError("gateway deadlines must be positive and finite")
        self._host = host
        self._port = port
        self._connect_timeout = connect_timeout
        self._write_timeout = write_timeout
        self._close_timeout = close_timeout
        self._reader: asyncio.StreamReader | None = None
        self._writer: asyncio.StreamWriter | None = None
        self._write_lock = asyncio.Lock()

    async def open(self) -> None:
        if self._writer is not None:
            raise SdnTransportError("gateway session is already open")
        try:
            self._reader, self._writer = await asyncio.wait_for(
                asyncio.open_connection(self._host, self._port), self._connect_timeout,
            )
        except OSError as error:
            raise SdnTransportError("gateway connection failed") from error

    async def read(self) -> bytes:
        reader = self._reader
        if reader is None:
            raise SdnTransportError("gateway session is closed")
        try:
            chunk = await reader.read(4096)
        except OSError as error:
            raise SdnTransportError("gateway read failed") from error
        if not chunk:
            raise SdnTransportError("gateway disconnected")
        return chunk

    async def _write(self, data: bytes) -> None:
        async with self._write_lock:
            writer = self._writer
            if writer is None or writer.is_closing():
                raise SdnTransportError("gateway session is closed")
            try:
                writer.write(data)
                await writer.drain()
            except asyncio.CancelledError:
                writer.transport.abort()
                raise
            except OSError as error:
                writer.transport.abort()
                raise SdnTransportError("gateway write failed; transmission is indeterminate") from error

    async def write(self, data: bytes) -> None:
        if not isinstance(data, bytes) or not data:
            raise SdnValidationError("gateway write requires nonempty bytes")
        try:
            await asyncio.wait_for(self._write(data), self._write_timeout)
        except asyncio.TimeoutError as error:
            raise SdnTransportError("gateway write timed out; transmission may be indeterminate") from error

    async def close(self) -> None:
        writer, self._writer = self._writer, None
        self._reader = None
        if writer is None:
            return
        writer.close()
        try:
            await asyncio.wait_for(writer.wait_closed(), self._close_timeout)
        except asyncio.CancelledError:
            writer.transport.abort()
            raise
        except OSError as error:
            writer.transport.abort()
            raise SdnTransportError("gateway close failed") from error