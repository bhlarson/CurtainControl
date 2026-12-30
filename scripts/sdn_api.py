#!/usr/bin/env python3
"""Read SDN motor feedback and optionally dispatch one approved percentage move."""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from curtain_control_app.sdn_api import CONTROLLER_ADDRESS, SdnApi, SdnError, SdnValidationError


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
log = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description=__doc__
    )

    parser.add_argument('-d', action='store_true',help='Wait for debugger attach')   
    parser.add_argument('-debug', type=bool, default=False, help='Wait for debugger attach')  
    parser.add_argument('-debug_port', type=int, default=3000, help='Debug port')
    parser.add_argument('-debug_address', type=str, default='0.0.0.0', help='Debug port')

    parser.add_argument(
        "--device_address",
        type=str,
        default="0x6796e",
        help="Device address for SDN network"
    )
    
    parser.add_argument(
        "--port",
        type=int,
        default=2000,
        help="ser2net port for SDN network"
    )

    parser.add_argument(
        "--address",
        type=str,
        default="192.168.1.89",
        help="ser2net IP address for SDN network"
    )

    parser.add_argument("--move-percent", "--move", dest="move_percent", type=int,
                        choices=range(101), metavar="0..100",
                        help="dispatch one absolute percentage move; omit for read-only operation")
    parser.add_argument("--confirm-legacy-source-unused", action="store_true", required=True,
                        help=f"confirm controller source 0x{CONTROLLER_ADDRESS:06X} is unused")
    parser.add_argument("--confirm-motion", action="store_true",
                        help="confirm motion preflight for the selected motor and target")

    args = parser.parse_args()
    if args.move_percent is not None and not args.confirm_motion:
        parser.error("--move-percent requires --confirm-motion")
    if args.d:
        args.debug = args.d
    
    return args


async def main(args: argparse.Namespace) -> int:
    """Main workflow."""
    
    try:
        host = args.address
        port = args.port
        motor = args.device_address

        api = SdnApi(host, port)
        await api.start()
        try:
            position = await api.get_position(motor, timeout=2.0)
            status = await api.get_status(motor, timeout=2.0)
            print(f"Initial Position: {position.position_percent}%, Status: {status.motor_status}")

            if args.move_percent is not None:
                if status.motor_status != "stopped":
                    raise SdnValidationError(f"motion requires stopped status; motor reports {status.motor_status}")
                receipt = await api.move(motor, value=args.move_percent)
                print(f"Sent {receipt.command.name} to 0x{receipt.motor:06X}; movement not verified")
        finally:
            await api.close()
        assert not api.connected
     
        return 0
        
    except SdnError as e:
        log.error(f"Failed exception: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    args = parse_args()
    print(args)
    if args.debug:
        print("Wait for debugger attach on {}:{}".format(args.debug_address, args.debug_port))
        import debugpy

        debugpy.listen(address=(args.debug_address, args.debug_port)) # Pause the program until a remote debugger is attached
        debugpy.wait_for_client() # Pause the program until a remote debugger is attached
        print("Debugger attached")

    exit_code = asyncio.run(main(args))
    sys.exit(exit_code)
