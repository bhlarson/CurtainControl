"""Real HTTP/process tests on loopback only; no device/provider network traffic."""
from contextlib import contextmanager
from pathlib import Path
import socket
import shutil
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen

import httpx
import pytest

from curtain_control_app.config import load_config, write_config_atomic
from examples.initial_system import run_example


ROOT = Path(__file__).resolve().parents[1]


def free_port():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


@contextmanager
def live_server(config_path, log_path, port):
    # Redirect to files instead of PIPE so a slow reader cannot deadlock the child.
    with (log_path.parent / "process-output.txt").open("w+") as output:
        process = subprocess.Popen(
            [sys.executable, str(ROOT / "curtain_control.py"), "--config", str(config_path),
             "--log-file", str(log_path), "--credentials", str(log_path.parent / "missing-creds.yaml")],
            cwd=ROOT, stdout=output, stderr=output,
        )
        try:
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    output.seek(0)
                    raise AssertionError(f"Server exited {process.returncode}: {output.read()}")
                try:
                    with urlopen(f"http://127.0.0.1:{port}/config", timeout=.2) as response:
                        if response.status == 200:
                            break
                except (URLError, TimeoutError, ConnectionError):
                    time.sleep(.05)
            else:
                raise AssertionError("Server did not become ready within 15 seconds")
            yield f"http://127.0.0.1:{port}"
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


def test_case04_public_example(tmp_path):
    assert run_example(tmp_path)["CASE-EX01"] == "passed"


def test_case04_real_http_configuration_and_restart(tmp_path):
    path = tmp_path / "config.yaml"
    log = tmp_path / "runtime.log"
    port = free_port()
    write_config_atomic(path, {"web": {"port": port}})
    with live_server(path, log, port) as base:
        with httpx.Client(base_url=base, trust_env=False) as client:
            assert client.get("/").status_code == 200
            assert "text/css" in client.get("/static/css/app.css").headers["content-type"]
            assert "Initial system ready" in client.get("/static/js/app.js").text
            update = {"web": {"port": port, "title": "Functional acceptance"}}
            assert client.put("/config", json=update).status_code == 200
            assert client.get("/config").json()["web"]["title"] == "Functional acceptance"
            assert load_config(path).web.title == "Functional acceptance"
            before = path.read_bytes()
            assert client.put("/config", json={"web": {"port": 0}}).status_code == 422
            assert path.read_bytes() == before
    with live_server(path, log, port) as base:
        with httpx.Client(base_url=base, trust_env=False) as client:
            assert client.get("/config").json()["web"]["title"] == "Functional acceptance"
    assert "Initial system started" in log.read_text()
    assert not (tmp_path / "missing-creds.yaml").exists()
    assert not (tmp_path / "control-state.json").exists()


def test_case02_real_process_startup_failures(tmp_path):
    config = tmp_path / "config.yaml"
    log = tmp_path / "runtime.log"
    for text in ["web: [secret-sentinel", "web:\n  port: -1\n"]:
        config.write_text(text, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(ROOT / "curtain_control.py"), "--config", str(config), "--log-file", str(log)],
            capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 1
        assert "secret-sentinel" not in result.stderr + log.read_text()
    bad_log = subprocess.run(
        [sys.executable, str(ROOT / "curtain_control.py"), "--log-file", str(tmp_path)],
        capture_output=True, text=True, timeout=10,
    )
    assert bad_log.returncode == 1
    assert "cannot initialize runtime log" in bad_log.stderr


def test_case02_bind_failure_logs_and_exits(tmp_path):
    config = tmp_path / "config.yaml"
    log = tmp_path / "runtime.log"
    with socket.socket() as occupied:
        occupied.bind(("127.0.0.1", 0))
        occupied.listen()
        write_config_atomic(config, {"web": {"port": occupied.getsockname()[1]}})
        result = subprocess.run(
            [sys.executable, str(ROOT / "curtain_control.py"), "--config", str(config), "--log-file", str(log)],
            capture_output=True, text=True, timeout=10,
        )
    assert result.returncode == 1
    assert "Startup/server failed" in log.read_text()


@pytest.mark.browser
def test_case04_browser_executes_production_javascript(tmp_path):
    browser = shutil.which("chromium") or shutil.which("google-chrome")
    if browser is None:
        browser = next((str(path) for path in [
            Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
            Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"),
        ] if path.is_file()), None)
    if browser is None:
        pytest.skip("Chrome/Chromium/Edge is required for the browser acceptance case")
    path = tmp_path / "config.yaml"
    log = tmp_path / "runtime.log"
    port = free_port()
    write_config_atomic(path, {"web": {"port": port, "title": "Browser verified <CurtainControl>"}})
    with live_server(path, log, port) as base:
        result = subprocess.run([
            browser, "--headless=new", "--no-first-run", "--disable-gpu",
            "--disable-background-networking", "--disable-component-update", "--disable-sync",
            f"--user-data-dir={tmp_path / 'browser-profile'}", "--dump-dom",
            "--virtual-time-budget=3000", base + "/",
        ], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
    assert result.returncode == 0, result.stderr
    assert "Initial system ready. Configuration loaded." in result.stdout
    assert 'id="application-title">Browser verified &lt;CurtainControl&gt;</h1>' in result.stdout
