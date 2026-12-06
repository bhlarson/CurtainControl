"""CASE-EX01: executable, tested public-interface example for the initial system.

Run from the repository root: python -m examples.initial_system
"""
from __future__ import annotations

import argparse
from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from curtain_control import create_app, main as server_main
from curtain_control_app.config import load_config


def run_example(work_dir: Path) -> dict[str, str]:
    work_dir.mkdir(parents=True, exist_ok=True)
    config_path = work_dir / "config.yaml"
    log_path = work_dir / "runtime.log"
    config_path.write_text("schema_version: 1\n", encoding="utf-8")
    settings = load_config(config_path, "initial")
    app = create_app(settings, {"config_path": config_path, "log_file": log_path})
    with TestClient(app) as client:
        for route in ["/", "/static/css/app.css", "/static/js/app.js", "/config"]:
            assert client.get(route).status_code == 200, route
        response = client.put("/config", json={"web": {"title": "Example system"}})
        assert response.status_code == 200
        assert load_config(config_path).web.title == "Example system"
        assert response.json()["restart_required"] is False
    assert "Z INFO curtaincontrol Initial system stopped" in log_path.read_text()
    assert not (work_dir / "control-state.json").exists()
    assert not (work_dir / "traces").exists()

    for invalid in ["web: [", "web:\n  port: 0\n"]:
        config_path.write_text(invalid, encoding="utf-8")
        assert server_main(["--config", str(config_path), "--log-file", str(log_path)]) == 1
    assert "Startup failed" in log_path.read_text()
    errors = StringIO()
    with redirect_stderr(errors):
        assert server_main(["--log-file", str(work_dir)]) == 1
    assert "cannot initialize runtime log" in errors.getvalue()
    return {"CASE-EX01": "passed", "static_and_api": "passed", "UTC_logging": "passed",
            "invalid_startup_and_log_failure": "passed", "hardware_and_providers": "not used"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-dir", type=Path, help="optional directory for example artifacts")
    args = parser.parse_args()
    if args.work_dir:
        result = run_example(args.work_dir)
    else:
        with TemporaryDirectory(prefix="curtaincontrol-example-") as directory:
            result = run_example(Path(directory))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
