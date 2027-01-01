#!/usr/bin/env python3
"""Read SDN motor feedback and optionally dispatch one approved percentage move."""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from curtain_control_app.sdn_api import CONTROLLER_ADDRESS, SdnApi, MoveType, SdnError, SdnValidationError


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
        default="0x067944",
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

    parser.add_argument("--move", type=int,
                        default=2500,
                        help="dispatch one absolute percentage move; omit for read-only operation")

    args = parser.parse_args()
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

            wink_status = await api.wink(motor)

            receipt = await api.move(motor, move_type=MoveType.DOWN_LIMIT)

            # module.exports.DownLimit = function (destAddr) {
            #     var moveData = module.exports.MoveData(module.exports.MoveEnum.DownLimit, 0);
            #     return module.exports.SomfyMsg(srcAddr, destAddr, module.exports.CommandEnum.CTRL_MOVETO, moveData);
            # };

            # module.exports.DownLimitGroup = function (groupAddr) {
            #     var moveData = module.exports.MoveData(module.exports.MoveEnum.DownLimit, 0);
            #     return module.exports.SomfyMsg(groupAddr, 0x0, module.exports.CommandEnum.CTRL_MOVETO, moveData);
            # };

            # module.exports.UpLimit = function (destAddr) {
            #     var moveData = module.exports.MoveData(module.exports.MoveEnum.UpLimit, 0);
            #     return module.exports.SomfyMsg(srcAddr, destAddr, module.exports.CommandEnum.CTRL_MOVETO, moveData);
            # };

            receipt = await api.move(motor, value=args.move, move_type= MoveType.PULSES)
            print(f"Sent {receipt.command.name} to 0x{receipt.motor:06X}; movement not verified")


            if args.move is not None:
                receipt = await api.move(motor, value=args.move, move_type= MoveType.PULSES)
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
