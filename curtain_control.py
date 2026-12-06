"""CurtainControl initial web application; later phases are deliberately not wired in."""
from __future__ import annotations

import argparse
from contextlib import asynccontextmanager
import logging
from pathlib import Path
import sys
from threading import Lock
import time
from typing import Any, Mapping
import yaml
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

from curtain_control_app.config import ConfigError, InitialSettings, load_config, write_config_atomic

# DEFAULT_CONFIG = Path("/etc/curtain-control/config.yaml")
# DEFAULT_CREDENTIALS = Path("/etc/curtain-control/creds.yaml")
# DEFAULT_LOG = Path("/etc/curtain-control/log.yaml")
DEFAULT_CONFIG = Path("config/config.yaml")
DEFAULT_CREDENTIALS = Path("creds.yaml")
DEFAULT_LOG = Path("log/log.yaml")
STATIC_DIR = Path(__file__).resolve().parent / "static"


class StartupError(Exception):
    """A safe startup message that contains no configuration values or secrets."""


class UTCFormatter(logging.Formatter):
    converter = time.gmtime


def setup_logging(path: str | Path) -> logging.Logger:
    try:
        handler = logging.FileHandler(path, encoding="utf-8")
    except OSError:
        raise StartupError("cannot initialize runtime log") from None
    handler.setFormatter(UTCFormatter(
        "%(asctime)s %(levelname)s curtaincontrol %(message)s", "%Y-%m-%dT%H:%M:%SZ",
    ))
    logger = logging.Logger("curtaincontrol", level=logging.INFO)
    logger.addHandler(handler)
    return logger


def close_logging(logger: logging.Logger) -> None:
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


def create_app(
    settings: InitialSettings, dependencies: Mapping[str, Any] | None = None,
) -> FastAPI:
    """Inject config_path, log_file, static_dir, or logger for local use and tests.

    Construction performs no file/device/provider I/O. Lifespan starts logging and
    checks static assets before serving. There are no later-phase services yet.
    """
    dependencies = dict(dependencies or {})
    config_path = Path(dependencies.get("config_path", DEFAULT_CONFIG))
    log_file = Path(dependencies.get("log_file", DEFAULT_LOG))
    static_dir = Path(dependencies.get("static_dir", STATIC_DIR))
    supplied_logger = dependencies.get("logger")
    lock = Lock()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            logger = supplied_logger or setup_logging(log_file)
        except StartupError as error:
            print(f"Startup failed: {error}", file=sys.stderr)
            raise
        app.state.logger = logger
        try:
            required = ["html/index.html", "css/app.css", "js/app.js"]
            if not all((static_dir / asset).is_file() for asset in required):
                logger.error("Startup failed: static assets unavailable")
                raise StartupError("static assets unavailable")
            logger.info("Initial system started")
            yield
        finally:
            logger.info("Initial system stopped")
            if supplied_logger is None:
                close_logging(logger)

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.settings = settings

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, error: RequestValidationError):
        # FastAPI's default validation response can echo input values.
        return JSONResponse(status_code=422, content={"error": "Invalid initial settings request"})

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(static_dir / "html/index.html")

    @app.get("/config")
    def read_config():
        with lock:
            return app.state.settings.model_dump(mode="json")

    @app.put("/config")
    def update_config(replacement: InitialSettings):
        with lock:
            try:
                accepted = write_config_atomic(config_path, replacement)
            except ConfigError:
                app.state.logger.error("Configuration update failed; current settings retained")
                return JSONResponse(status_code=503, content={"error": "Cannot persist configuration"})
            app.state.settings = accepted
            restart_required = (accepted.web.host, accepted.web.port) != (settings.web.host, settings.web.port)
            app.state.logger.info("Configuration updated")
            return {"configuration": accepted.model_dump(mode="json"),
                    "restart_required": restart_required}

    app.mount("/static", StaticFiles(directory=static_dir, check_dir=False), name="static")
    return app

def run_server(app: FastAPI, settings: InitialSettings, *, reload: bool = False) -> bool:
    server = uvicorn.Server(uvicorn.Config(
        app, host=settings.web.host, port=settings.web.port, reload=reload,
    ))
    server.run()
    return server.started


def main(argv: list[str] | argparse.Namespace | None = None) -> int:
    args = argv if isinstance(argv, argparse.Namespace) else parse_arguments(argv)

    try:
        logger = setup_logging(args.log_file)
    except StartupError as error:
        print(f"Startup failed: {error}", file=sys.stderr)
        return 1
    try:
        settings = load_config(args.config)
        app = create_app(settings, {"config_path": args.config, "logger": logger})
        if not run_server(app, settings):
            logger.error("Startup/server failed: web server did not start")
            return 1
        return 0

    except ConfigError as error:
        logger.error("Startup failed: %s", error)
        return 1
    except (Exception, SystemExit):
        logger.error("Startup/server failed; shutting down")
        return 1
    finally:
        close_logging(logger)

def parse_arguments(argv: list[str] | None = None):
    import argparse

    parser = argparse.ArgumentParser(description="CurtainControl initial web server")

    parser.add_argument('-d', action='store_true',help='Wait for debuggee attach')   
    parser.add_argument('-debug', type=bool, default=False, help='Wait for debuggee attach')  
    parser.add_argument('-debug_port', type=int, default=3000, help='Debug port')
    parser.add_argument('-debug_address', type=str, default='0.0.0.0', help='Debug address')


    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=5000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")

    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--credentials", type=Path, default=DEFAULT_CREDENTIALS,
                        help="reserved for enabled providers; not read by the initial system")
    parser.add_argument("--log-file", type=Path, default=DEFAULT_LOG)

    args = parser.parse_args(argv)
    if args.d:
        args.debug = args.d


    print(yaml.dump(args.__dict__, default_flow_style=False) )

    return args

if __name__ == "__main__":
    args = parse_arguments()
    if args.debug:
            print("Wait for debugger attach on {}:{}".format(args.debug_address, args.debug_port))
            import debugpy

            debugpy.listen(address=(args.debug_address, args.debug_port)) # Pause the program until a remote debugger is attached
            debugpy.wait_for_client() # Pause the program until a remote debugger is attached
            print("Debugger attached")

    sys.exit(main(args))
