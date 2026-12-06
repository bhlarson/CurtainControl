"""Rig-profile loader checks. These never open a port or require a rig."""
from __future__ import annotations

from pathlib import Path

import pytest

from helpers.rig_profile import RigProfile, RigProfileError, load_rig_profile

VALID_PROFILE = """
{
  "rig_identity": "bench-01",
  "adapter": {"port": "/dev/ttyUSB0", "baudrate": 4800, "bytesize": 8, "parity": "odd", "stopbits": 1},
  "read_only_fixture": {"request_hex": "AABB", "expected_response_hex": "CCDD", "timeout_seconds": 0.5}
}
"""


def test_valid_profile_loads_and_decodes_hex_fixtures(tmp_path: Path) -> None:
    path = tmp_path / "rig.json"
    path.write_text(VALID_PROFILE, encoding="utf-8")
    profile = load_rig_profile(path)
    assert isinstance(profile, RigProfile)
    assert profile.rig_identity == "bench-01"
    assert profile.read_only_fixture.request_bytes == b"\xAA\xBB"
    assert profile.read_only_fixture.expected_response_bytes == b"\xCC\xDD"


def test_missing_file_raises_rig_profile_error(tmp_path: Path) -> None:
    with pytest.raises(RigProfileError):
        load_rig_profile(tmp_path / "absent.json")


def test_invalid_json_raises_rig_profile_error(tmp_path: Path) -> None:
    path = tmp_path / "rig.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(RigProfileError):
        load_rig_profile(path)


@pytest.mark.parametrize(
    "broken_field,broken_value",
    [("adapter", {"port": "/dev/ttyUSB0", "baudrate": -1}), ("rig_identity", "")],
)
def test_schema_violations_raise_rig_profile_error(tmp_path: Path, broken_field, broken_value) -> None:
    import json

    document = {
        "rig_identity": "bench-01",
        "adapter": {"port": "/dev/ttyUSB0", "baudrate": 4800, "bytesize": 8, "parity": "odd", "stopbits": 1},
        "read_only_fixture": {"request_hex": "AABB", "timeout_seconds": 0.5},
    }
    document[broken_field] = broken_value
    path = tmp_path / "rig.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(RigProfileError):
        load_rig_profile(path)


def test_example_rig_profile_is_a_valid_placeholder() -> None:
    """The committed placeholder parses but is clearly not a real fixture."""
    example = Path(__file__).parent / "rig.hardware.example.json"
    profile = load_rig_profile(example)
    assert profile.rig_identity.startswith("PLACEHOLDER")
    assert profile.read_only_fixture.expected_response_bytes == b""
