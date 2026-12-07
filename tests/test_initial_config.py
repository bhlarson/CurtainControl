from datetime import datetime, timedelta, timezone

import pytest
import yaml

from curtain_control_app import config
from curtain_control_app.config import (ConfigError, InitialSettings, load_config, load_credentials,
                    normalize_sdn_address, utc_timestamp, validate_config, write_config_atomic)


@pytest.mark.parametrize(("gateway", "error"), [
    (None, "real mode requires a gateway section"),
    ({"host": "127.0.0.1", "port": 65536}, "gateway.port"),
    ({"host": "127.0.0.1", "port": 2000, "write_timeout_seconds": float("inf")},
     "gateway.write_timeout_seconds"),
    ({"host": "127.0.0.1", "port": 2000}, None),
])
def test_real_configuration_requires_a_valid_gateway(gateway, error):
    document = {"schema_version": 1, "sdn": {"mode": "real"},
                "location": {"latitude": 0, "longitude": 0, "timezone": "UTC"}}
    if gateway is not None:
        document["gateway"] = gateway
    if error is not None:
        with pytest.raises(ConfigError, match=error):
            validate_config(document)
    else:
        assert validate_config(document).gateway is not None


def test_simulated_configuration_does_not_require_gateway():
    settings = validate_config({
        "schema_version": 1, "sdn": {"mode": "simulated", "simulation": {}},
        "location": {"latitude": 0, "longitude": 0, "timezone": "UTC"},
    })
    assert settings.gateway is None
    assert settings.sdn.simulation is not None


def test_case02_minimal_yaml_requires_no_later_settings(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text("schema_version: 1\n", encoding="utf-8")
    settings = load_config(path, "initial")
    assert settings.web.port == 8000
    assert sorted(p.name for p in tmp_path.iterdir()) == ["config.yaml"]


@pytest.mark.parametrize("document", [
    "web: [", "[]", "null", "web:\n  port: 0", "web:\n  port: true",
    "schema_version: 99", "sdn:\n  mode: real",
    "!!python/object/apply:os.system ['echo unsafe']",
])
def test_case02_invalid_or_unimplemented_settings_fail_safely(tmp_path, document):
    path = tmp_path / "config.yaml"
    path.write_text(document, encoding="utf-8")
    with pytest.raises(ConfigError) as error:
        load_config(path)
    assert document not in str(error.value)


def test_case03_yaml_round_trip_and_failed_write_preserves_old_file(tmp_path, monkeypatch):
    path = tmp_path / "config.yaml"
    write_config_atomic(path, InitialSettings())
    changed = {"web": {"title": "Updated title"}}
    assert write_config_atomic(path, changed).web.title == "Updated title"
    assert yaml.safe_load(path.read_text())["web"]["title"] == "Updated title"
    before = path.read_bytes()

    def fail_replace(*args):
        raise OSError("sensitive path")

    monkeypatch.setattr(config.os, "replace", fail_replace)
    with pytest.raises(ConfigError, match="cannot write configuration file"):
        write_config_atomic(path, {"web": {"title": "Rejected title"}})
    assert path.read_bytes() == before
    assert list(tmp_path.glob("*.tmp")) == []


def test_case03_invalid_update_preserves_old_file(tmp_path):
    path = tmp_path / "config.yaml"
    write_config_atomic(path, InitialSettings())
    before = path.read_bytes()
    with pytest.raises(ConfigError):
        write_config_atomic(path, {"web": {"port": -1}})
    assert path.read_bytes() == before


def test_secrets_are_masked_and_validation_does_not_echo_values(tmp_path):
    path = tmp_path / "creds.yaml"
    secret = "provider-secret-sentinel"
    path.write_text(f"weather:\n  api_key: {secret}\n", encoding="utf-8")
    path.chmod(0o600)
    credentials = load_credentials(path)
    assert secret not in repr(credentials)
    path.write_text(f"{secret}: {secret}\n", encoding="utf-8")
    with pytest.raises(ConfigError) as error:
        load_credentials(path)
    assert secret not in str(error.value)


def test_case05_utc_normalizes_offsets_and_rejects_naive_time():
    when = datetime(2026, 10, 17, 5, 30, tzinfo=timezone(timedelta(hours=-7)))
    assert utc_timestamp(when) == "2026-10-17T12:30:00Z"
    with pytest.raises(ValueError):
        utc_timestamp(datetime(2026, 10, 17))


def test_case05_sdn_hex_convention():
    assert normalize_sdn_address("0x0671e4") == "0x0671E4"
    for invalid in [123, True, "123456", "0x12", "0xGGGGGG", "0671E4"]:
        with pytest.raises(ValueError):
            normalize_sdn_address(invalid)
