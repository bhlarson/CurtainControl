# Run the initial system

This implements the specification's Overall System Definition, before Milestone 1. It serves a basic browser page, loads YAML settings, exposes GET/PUT `/config`, and writes UTC runtime logs. Serial, SDN, Controller, simulation, scheduling, weather, and diagnostic reporting are added in their numbered milestones. Existing module source is retained but is not constructed or imported by this application. Browser authentication is deferred.

Use Python 3.11 or later. Create a virtual environment and install the initial dependencies:

```text
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv/Scripts/python.exe -m pip install -r requirements-dev.txt
Copy-Item config.example.yaml config.yaml
.venv/Scripts/python.exe curtain_control.py --config config.yaml --log-file runtime.log
```

Linux / Raspberry Pi:

```sh
.venv/bin/python -m pip install -r requirements-dev.txt
cp config.example.yaml config.yaml
.venv/bin/python curtain_control.py --config config.yaml --log-file runtime.log
```

Use `requirements.txt` instead for runtime-only installation. `requirements-future.txt` preserves dependencies needed by later milestones; the initial application does not require them. The initial system does not read `creds.yaml`, even if `--credentials` names a missing file, because no providers are enabled. `creds.example.yaml` contains only placeholders for future use.

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). The page fetches `/config`, displays the configured title, and reports readiness. Stop with Ctrl+C. The current checkout defaults to `config/config.yaml`, `creds.yaml`, and `log/log.yaml`; `--config`, `--credentials`, and `--log-file` override them. The specification's production destinations are under `/etc/curtain-control/`; supply those paths explicitly for production. The last path is a log destination, despite its YAML extension. The listener uses `web.host` and `web.port` from YAML, not the existing host/port/reload parser flags.

Settings are limited to this initial composition:

```yaml
schema_version: 1
web:
  host: "127.0.0.1"
  port: 8000
  title: "CurtainControl"
```

All fields have these defaults; `schema_version: 1` alone is valid. Invalid/unknown settings, unreadable YAML, missing static assets, and listener startup failure stop startup with a logged error and nonzero exit. If logging cannot initialize, the error goes to stderr. No state/trace destinations or hardware are needed. `config.yaml`, populated credentials, and local logs are ignored by Git.

## Configuration API

`GET /config` returns the accepted configuration as JSON. `PUT /config` is a complete replacement, with defaults applied to omitted fields. For example, using `curl` (`curl.exe` in Windows PowerShell):

```sh
curl http://127.0.0.1:8000/config
curl -X PUT http://127.0.0.1:8000/config \
  -H 'Content-Type: application/json' \
  -d '{"schema_version":1,"web":{"host":"127.0.0.1","port":8000,"title":"My curtains"}}'
```

Successful response:

```json
{
  "configuration": {
    "schema_version": 1,
    "web": {"host": "127.0.0.1", "port": 8000, "title": "My curtains"}
  },
  "restart_required": false
}
```

The API validates and atomically persists YAML before changing accepted settings. Invalid input returns 422; a failed write returns 503 and preserves the current file/settings. Refresh the page to display a new title. Changing host/port returns `restart_required: true`; restart the server to use the new listener address. External file edits are loaded at the next start. There is no file watcher or separate update service.

## Verification and executable example

```text
python -m pytest -q
python -m examples.initial_system
```

Use your virtual environment's Python executable. The example exercises production interfaces using temporary files and FastAPI TestClient; tests also start a real loopback HTTP server. The browser test executes the production JavaScript in installed Chrome, Chromium, or Edge; it explicitly skips if no supported browser is installed. No hardware or weather endpoint is used. Initial results and each PACR step are in [the implementation report](../curtain_control_implementation.md).

The fourth iteration verified the current `.venv` interpreter successfully. Earlier iterations used an ignored portable runtime as a local workaround:

```text
.runtime/python/python.exe curtain_control.py --config config.yaml --log-file runtime.log
.runtime/python/python.exe -m pytest -q -p no:cacheprovider --basetemp=.runtime/test-new-run
.runtime/python/python.exe -m examples.initial_system --work-dir .runtime/example-new-run
```

Copy config.example.yaml to config.yaml before launching, as shown above. Use a fresh `--basetemp` path in this restricted workspace. These local runtime files are not part of the application or committed source. Browser acceptance requires permission to launch browser subprocesses; it ran successfully outside the restrictive process sandbox. Graceful application cleanup is verified through FastAPI lifespan; the real-process test harness terminates its test servers in a final cleanup block.
