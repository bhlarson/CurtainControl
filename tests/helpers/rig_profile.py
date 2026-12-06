"""Milestone 1 serial-only rig profile: a validated read-only hardware fixture.

Scope: adapter settings plus one approved non-moving request/reply fixture
for SerialInterface's SI06 acceptance. This is not the general SDN/motor rig
profile (motor/group addresses, percentage ranges, movement cases) that
later milestones define; those extend this document, they do not replace it.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RigProfileError(Exception):
    """Raised when an explicitly requested rig profile is missing or invalid."""


class RigAdapterSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    port: str = Field(min_length=1)
    baudrate: int = Field(4800, gt=0)
    bytesize: Literal[7, 8] = 8
    parity: Literal["odd", "even", "none"] = "odd"
    stopbits: Literal[1, 2] = 1


class RigReadOnlyFixture(BaseModel):
    """One approved non-moving request and its expected reply."""

    model_config = ConfigDict(extra="forbid")

    request_hex: str = Field(pattern=r"^[0-9A-Fa-f]+$")
    expected_response_hex: str = Field("", pattern=r"^[0-9A-Fa-f]*$")
    timeout_seconds: float = Field(1.0, gt=0)

    @property
    def request_bytes(self) -> bytes:
        return bytes.fromhex(self.request_hex)

    @property
    def expected_response_bytes(self) -> bytes:
        return bytes.fromhex(self.expected_response_hex)


class RigProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rig_identity: str = Field(min_length=1)
    adapter: RigAdapterSettings
    read_only_fixture: RigReadOnlyFixture


def load_rig_profile(path: Path) -> RigProfile:
    """Load and validate a rig profile; raise RigProfileError on any problem.

    Never used for the default (mock-only) test session: callers must only
    invoke this when a rig profile was explicitly requested.
    """
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as error:
        raise RigProfileError(f"cannot read rig profile {path}: {error}") from None
    try:
        document = json.loads(raw)
    except json.JSONDecodeError as error:
        raise RigProfileError(f"rig profile {path} is not valid JSON: {error}") from None
    try:
        return RigProfile.model_validate(document)
    except Exception as error:
        raise RigProfileError(f"rig profile {path} failed validation: {error}") from None
