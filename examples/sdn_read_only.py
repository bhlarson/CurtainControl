"""Read the position and status of Sunroom SE1 through an approved ser2net rig."""
from __future__ import annotations

import argparse
import asyncio
import json

from curtain_control_app.sdn_api import CONTROLLER_ADDRESS, SdnApi, SdnError


MOTOR = 0x067944


async def read_motor(host: str, port: int) -> dict[str, object]:
    api = SdnApi(host, port)
    await api.start()
    try:
        position = await api.get_position(MOTOR, timeout=2.0)
        status = await api.get_status(MOTOR, timeout=2.0)
    finally:
        await api.close()
    return {
        "motor": f"0x{MOTOR:06X}",
        "position": position.model_dump(mode="json"),
        "status": status.model_dump(mode="json"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--confirm-read-only-rig", action="store_true", required=True)
    parser.add_argument("--confirm-legacy-source-unused", action="store_true", required=True,
                        help=f"confirm SDN node address 0x{CONTROLLER_ADDRESS:06X} is unused on the rig")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(asyncio.run(read_motor(args.host, args.port))))
    except SdnError as error:
        parser.exit(1, f"SDN query failed: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())