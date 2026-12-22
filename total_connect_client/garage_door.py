"""Total Connect Garage Door."""

import logging
from enum import Enum
from typing import Any, Final

from .const import PROJECT_URL
from .exceptions import TotalConnectError

LOGGER: Final = logging.getLogger(__name__)


class GarageDoorState(Enum):
    """Represent GarageDoorState.

    Observed values are 'closed', 'opening', and 'open'; 'closing' is
    expected by symmetry but not yet confirmed. This is reverse-engineered
    from one account, not a vendor spec, so an unrecognized value falls
    back to UNKNOWN rather than raising.
    """

    CLOSED = "closed"
    OPENING = "opening"
    OPEN = "open"
    CLOSING = "closing"
    UNKNOWN = "unknown"


class TotalConnectGarageDoor:
    """Do not create instances of this class yourself."""

    def __init__(self, door: dict[str, Any]) -> None:
        """Initialize from one entry of Wifigaragedoors.garageDoors."""
        door_id = door.get("id")
        if door_id is None:
            raise TotalConnectError("garage door id is required")
        self.door_id: str = door_id
        self.name: str | None = None
        self.state: GarageDoorState = GarageDoorState.UNKNOWN
        self.can_remote_close: bool = False
        self.gateway_id: str | None = None
        self.online: bool | None = None
        self.battery_low: bool | None = None
        self.switch_id: int | None = None
        self._unknown_state_reported: bool = False
        self._update(door)

    def __str__(self) -> str:  # pragma: no cover
        """Return a string that is printable."""
        return (
            f"Garage Door {self.door_id} - {self.name}\n"
            f"  State: {self.state}\t"
            f"Online: {self.online}\t"
            f"Battery Low: {self.battery_low}\n"
            f"  Can Remote Close: {self.can_remote_close}\t"
            f"Gateway: {self.gateway_id}\t"
            f"Switch ID: {self.switch_id}\n\n"
        )

    def is_open(self) -> bool:
        """Return true if the door is open."""
        return self.state == GarageDoorState.OPEN

    def is_closed(self) -> bool:
        """Return true if the door is closed."""
        return self.state == GarageDoorState.CLOSED

    def is_opening(self) -> bool:
        """Return true if the door is opening."""
        return self.state == GarageDoorState.OPENING

    def is_closing(self) -> bool:
        """Return true if the door is closing."""
        return self.state == GarageDoorState.CLOSING

    def _update(self, door: dict[str, Any]) -> None:
        """Update garage door state from a garageDoors[] entry.

        Unlike almost every other Total Connect response, this endpoint's
        fields are snake_case (state, gateway_id, battery_low) rather than
        the PascalCase (ZoneID, PartitionID) used everywhere else.
        """
        if not door:
            raise TotalConnectError("Missing data in garage door update")

        door_id = door.get("id")
        if not self.door_id == door_id:
            raise TotalConnectError("Garage door id mismatch")

        self.name = door.get("name", self.name)

        state_value = door.get("state")
        try:
            self.state = GarageDoorState(state_value)
        except ValueError:
            if not self._unknown_state_reported:
                LOGGER.warning(
                    f"unknown garage door state {state_value} in {door}: "
                    f"please report at {PROJECT_URL}/issues"
                )
                self._unknown_state_reported = True
            self.state = GarageDoorState.UNKNOWN

        self.can_remote_close = str(door.get("can_remote_close")).lower() == "yes"
        self.gateway_id = door.get("gateway_id", self.gateway_id)
        self.online = door.get("online", self.online)
        self.battery_low = door.get("battery_low", self.battery_low)

        switch_configuration = door.get("switchConfiguration")
        if switch_configuration:
            self.switch_id = switch_configuration.get("SwitchID", self.switch_id)
