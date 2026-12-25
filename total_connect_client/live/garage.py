"""Command-line tool to test myQ garage door status against a real account.

There is no open/close control support yet -- this only exercises discovery
and status polling. Open or close the door with the myQ app or a physical
remote while this runs to confirm state changes are reported correctly.

Usage:
    python -m total_connect_client.live.garage username [interval_seconds]

Args:
    username: Total Connect username
    interval_seconds: optional, seconds between polls (default 3)
"""

import getpass
import logging
import sys
import time
from typing import Final, NoReturn

from ..client import TotalConnectClient
from ..garage_door import GarageDoorState

logging.basicConfig(filename="test.log", level=logging.DEBUG)

DEFAULT_INTERVAL: Final[int] = 3


def usage() -> NoReturn:
    """Print usage instructions."""
    print("usage:  python -m total_connect_client.live.garage username [interval_seconds]\n")
    print("Discovers garage doors on every location and polls their status,")
    print("printing any state changes. Open/close the door via the myQ app or a")
    print("physical remote while this runs. Press Ctrl+C to stop.")
    print("There is no open/close control support yet.")
    sys.exit()


if len(sys.argv) < 2 or len(sys.argv) > 3:
    usage()

USERNAME: Final[str] = sys.argv[1]
INTERVAL: Final[int] = int(sys.argv[2]) if len(sys.argv) == 3 else DEFAULT_INTERVAL
PASSWORD: Final[str] = getpass.getpass()

TC: Final[TotalConnectClient] = TotalConnectClient(USERNAME, PASSWORD)

last_state: dict[tuple[int, str], GarageDoorState] = {}

for location_id, location in TC.locations.items():
    location.get_garage_doors()
    if not location.garage_doors:
        print(f"Location {location_id} ({location.location_name}): no garage doors found")
        continue
    print(
        f"Location {location_id} ({location.location_name}): "
        f"{len(location.garage_doors)} garage door(s)"
    )
    for door in location.garage_doors.values():
        print(f"  {door.door_id} ({door.name}): {door.state.value}")
        last_state[(location_id, door.door_id)] = door.state

if not last_state:
    print("\nNo garage doors found on any location. Nothing to poll.")
    sys.exit()

print(f"\nPolling every {INTERVAL} second(s) for changes. Press Ctrl+C to stop.")

try:
    while True:
        time.sleep(INTERVAL)
        for location_id, location in TC.locations.items():
            location.get_garage_doors()
            for door in location.garage_doors.values():
                key = (location_id, door.door_id)
                previous = last_state.get(key)
                if previous != door.state:
                    print(f"  {door.door_id} ({door.name}): {previous} -> {door.state.value}")
                    last_state[key] = door.state
except KeyboardInterrupt:
    print("\nStopped.")

TC.log_out()
