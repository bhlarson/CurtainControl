#!/usr/bin/env python3
"""Document ingestion script for DrawingCheck system.

Ingests documents from S3/local storage, parses them using the
sci-ai-context-retrieve service, and indexes them into Milvus.
"""

import argparse
import asyncio
import yaml
import logging
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
from curtain_control_app.sdn_api import CONTROLLER_ADDRESS, Command, SdnApi, build_query 


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
log = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Ingest documents into DrawingCheck system"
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

    args = parser.parse_args()
    if args.d:
        args.debug = args.d
    
    return args


async def main(args):
    """Main workflow."""
    
    try:
        host = args.address
        port = args.port
        motor = int(args.device_address, 0)

        api = SdnApi(host, port)
        await api.start()
        try:
            position = await api.get_position(motor, timeout=2.0)
            status = await api.get_status(motor, timeout=2.0)
            print(f"Initial Position: {position.position_percent}%, Status: {status.motor_status}")

            position = await api.move(motor, 33, timeout=2.0)
            status = await api.get_status(motor, timeout=2.0)
            print(f"Position after move: {position.position_percent}%, Status: {status.motor_status}")
        finally:
            await api.close()
        assert not api.connected
     
        return 0
        
    except Exception as e:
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
