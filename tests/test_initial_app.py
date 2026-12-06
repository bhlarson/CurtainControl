from pathlib import Path
import re
import subprocess
import sys

from fastapi.testclient import TestClient
import pytest

import curtain_control
from curtain_control import StartupError, create_app
from curtain_control_app import config
from curtain_control_app.config import InitialSettings, load_config, write_config_atomic


@pytest.fixture
def running_app(tmp_path):
    path = tmp_path / "config.yaml"
    write_config_atomic(path, InitialSettings())
    log = tmp_path / "runtime.log"
    app = create_app(load_config(path), {"config_path": path, "log_file": log})
    with TestClient(app) as client:
        yield client, path, log


def test_case01_static_delivery_without_authentication(running_app):
    client, path, log = running_app
    page = client.get("/")
    assert page.status_code == 200
    assert '<h1 id="application-title">CurtainControl</h1>' in page.text
    assert 'name="viewport"' in page.text
    for asset, content_type in [("/static/css/app.css", "text/css"),
                                ("/static/js/app.js", "javascript")]:
        response = client.get(asset)
        assert response.status_code == 200
        assert content_type in response.headers["content-type"]
    assert client.get("/config").status_code == 200
    assert client.get("/static/../config.yaml").status_code == 404
    assert client.get("/static/%2e%2e/config.yaml").status_code == 404
    assert client.get("/static/creds.yaml").status_code == 404


def test_case03_api_persistence_validation_and_restart(running_app, monkeypatch):
    client, path, log = running_app
    response = client.put("/config", json={"web": {"title": "Living room"}})
    assert response.status_code == 200
    assert response.json()["restart_required"] is False
    assert load_config(path).web.title == "Living room"
    before = path.read_bytes()
    invalid = client.put("/config", json={"provider-secret-sentinel": "private"})
    assert invalid.status_code == 422
    assert "provider-secret-sentinel" not in invalid.text
    assert path.read_bytes() == before

    def fail_replace(*args):
        raise OSError("private secret")

    monkeypatch.setattr(config.os, "replace", fail_replace)
    rejected = client.put("/config", json={"web": {"title": "Unwritten"}})
    assert rejected.status_code == 503
    assert client.get("/config").json()["web"]["title"] == "Living room"
    assert path.read_bytes() == before
    assert "private secret" not in log.read_text()


def test_case03_file_edits_wait_for_startup(running_app):
    client, path, log = running_app
    write_config_atomic(path, {"web": {"title": "Next start"}})
    assert client.get("/config").json()["web"]["title"] == "CurtainControl"
    restarted = create_app(load_config(path), {"config_path": path, "log_file": log.parent / "next.log"})
    with TestClient(restarted) as next_client:
        assert next_client.get("/config").json()["web"]["title"] == "Next start"


def test_case03_host_port_updates_report_restart_required(running_app):
    client, path, log = running_app
    response = client.put("/config", json={"web": {"port": 8001}})
    assert response.json()["restart_required"] is True
    assert load_config(path).web.port == 8001


def test_case02_missing_static_assets_fails_before_serving(tmp_path):
    log = tmp_path / "runtime.log"
    app = create_app(InitialSettings(), {"log_file": log, "static_dir": tmp_path / "missing"})
    with pytest.raises(StartupError, match="static assets unavailable"):
        with TestClient(app):
            pytest.fail("startup should fail")
    assert "Startup failed" in log.read_text()


def test_case04_lifespan_logs_utc_and_closes_file(tmp_path):
    log = tmp_path / "runtime.log"
    app = create_app(InitialSettings(), {"log_file": log})
    with TestClient(app) as client:
        assert client.get("/").status_code == 200
    lines = log.read_text().splitlines()
    assert any("Initial system started" in line for line in lines)
    assert any("Initial system stopped" in line for line in lines)
    assert all(re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z ", line) for line in lines)
    log.rename(tmp_path / "closed.log")  # Windows refuses this if FileHandler leaked.


def test_case01_imports_do_not_require_future_dependencies(tmp_path):
    script = '''
import sys
blocked = {'curtain_control_app.controller', 'curtain_control_app.serial_interface',
           'curtain_control_app.sdn_api', 'curtain_control_app.sdn_sim',
           'serial', 'croniter', 'astral', 'ephem', 'httpx', 'sqlite3', 'mysql'}
class Guard:
    def find_spec(self, fullname, path=None, target=None):
        if fullname in blocked:
            raise AssertionError('future dependency imported: ' + fullname)
sys.meta_path.insert(0, Guard())
from curtain_control_app.config import InitialSettings
from curtain_control import create_app
create_app(InitialSettings())
print('initial imports isolated')
'''
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
    assert "initial imports isolated" in result.stdout


def test_case02_cli_invalid_yaml_logs_and_returns_nonzero(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text("web: [private-secret-sentinel", encoding="utf-8")
    log = tmp_path / "runtime.log"
    assert curtain_control.main(["--config", str(path), "--log-file", str(log)]) == 1
    assert "Startup failed" in log.read_text()
    assert "private-secret-sentinel" not in log.read_text()


def test_case02_logger_failure_uses_stderr_and_nonzero(tmp_path, capsys):
    directory = tmp_path / "directory"
    directory.mkdir()
    assert curtain_control.main(["--log-file", str(directory)]) == 1
    assert "cannot initialize runtime log" in capsys.readouterr().err


def test_case02_startup_does_not_read_inactive_credentials(tmp_path, monkeypatch):
    path = tmp_path / "config.yaml"
    write_config_atomic(path, InitialSettings())
    log = tmp_path / "runtime.log"

    def serve(app, settings):
        with TestClient(app) as client:
            assert client.get("/").status_code == 200
        return True

    monkeypatch.setattr(curtain_control, "run_server", serve)
    assert curtain_control.main(["--config", str(path), "--credentials", str(tmp_path / "absent.yaml"),
                      "--log-file", str(log)]) == 0


def test_case02_server_start_failure_returns_nonzero(tmp_path, monkeypatch):
    path = tmp_path / "config.yaml"
    write_config_atomic(path, InitialSettings())
    log = tmp_path / "runtime.log"
    monkeypatch.setattr(curtain_control, "run_server", lambda app, settings: False)
    assert curtain_control.main(["--config", str(path), "--log-file", str(log)]) == 1
    assert "web server did not start" in log.read_text()


def test_case02_cli_uses_yaml_listener_and_returns_success(tmp_path, monkeypatch):
    path = tmp_path / "config.yaml"
    log = tmp_path / "runtime.log"
    write_config_atomic(path, {"web": {"host": "127.0.0.1", "port": 8123}})
    received = []

    def serve(app, settings):
        received.append((settings.web.host, settings.web.port))
        with TestClient(app) as client:
            assert client.get("/config").json()["web"]["port"] == 8123
        return True

    monkeypatch.setattr(curtain_control, "run_server", serve)
    assert curtain_control.main(["--config", str(path), "--log-file", str(log)]) == 0
    assert received == [("127.0.0.1", 8123)]
