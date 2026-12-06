"""Shared pytest configuration for hardware opt-in.

Default collection never opens a real serial port. A hardware test is
skipped unless --rig-config selects an explicitly approved profile; an
explicitly requested but missing or invalid profile fails visibly instead
of silently skipping, per the backend/rig requirements in
docs/curtain-control-requirements.md#mocked-simulated-and-real-communication-backends.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from helpers.rig_profile import RigProfile, RigProfileError, load_rig_profile


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--rig-config",
        action="store",
        default=None,
        help="Path to an approved Milestone 1 read-only serial rig profile (JSON). "
             "Omit to leave hardware acceptance not run.",
    )


@pytest.fixture(scope="session")
def rig_profile(request: pytest.FixtureRequest) -> RigProfile:
    raw_path = request.config.getoption("--rig-config")
    if not raw_path:
        pytest.skip("no --rig-config supplied; SI06 hardware acceptance not run")
    try:
        return load_rig_profile(Path(raw_path))
    except RigProfileError as error:
        pytest.fail(f"explicit --rig-config is invalid: {error}", pytrace=False)
