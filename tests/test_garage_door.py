"""Test TotalConnectGarageDoor."""

import pytest

from total_connect_client.exceptions import TotalConnectError
from total_connect_client.garage_door import GarageDoorState, TotalConnectGarageDoor

DOOR_CLOSED = {
    "id": "DOOR1",
    "name": "Big Garage Door",
    "state": "closed",
    "can_remote_close": "yes",
    "gateway_id": "GATEWAY1",
    "online": True,
    "battery_low": False,
    "switchConfiguration": {"SwitchID": 101, "SwitchConfigState": 1, "IsWHEnabled": False},
}


def test_garage_door_closed():
    """A closed door reports is_closed() and parses switch/gateway info."""
    door = TotalConnectGarageDoor(DOOR_CLOSED)
    assert door.door_id == "DOOR1"
    assert door.name == "Big Garage Door"
    assert door.state == GarageDoorState.CLOSED
    assert door.is_closed() is True
    assert door.is_open() is False
    assert door.is_opening() is False
    assert door.is_closing() is False
    assert door.can_remote_close is True
    assert door.gateway_id == "GATEWAY1"
    assert door.online is True
    assert door.battery_low is False
    assert door.switch_id == 101


def test_garage_door_open():
    """An open door reports is_open()."""
    door = TotalConnectGarageDoor({**DOOR_CLOSED, "state": "open"})
    assert door.is_open() is True
    assert door.is_closed() is False


def test_garage_door_opening():
    """A door mid-open reports is_opening()."""
    door = TotalConnectGarageDoor({**DOOR_CLOSED, "state": "opening"})
    assert door.is_opening() is True
    assert door.is_open() is False
    assert door.is_closed() is False


def test_garage_door_closing():
    """A door mid-close reports is_closing()."""
    door = TotalConnectGarageDoor({**DOOR_CLOSED, "state": "closing"})
    assert door.is_closing() is True
    assert door.is_open() is False
    assert door.is_closed() is False


def test_garage_door_can_remote_close_no():
    """can_remote_close is False when the API reports 'no'."""
    door = TotalConnectGarageDoor({**DOOR_CLOSED, "can_remote_close": "no"})
    assert door.can_remote_close is False


def test_garage_door_without_switch_configuration():
    """A door with no switchConfiguration leaves switch_id unset rather than raising."""
    data = {k: v for k, v in DOOR_CLOSED.items() if k != "switchConfiguration"}
    door = TotalConnectGarageDoor(data)
    assert door.switch_id is None


def test_garage_door_unknown_state_logs_warning_and_falls_back(caplog):
    """An unrecognized state is logged once and parsed as UNKNOWN, matching the
    project's empirical (not vendor-spec) treatment of unrecognized enum values."""
    door = TotalConnectGarageDoor({**DOOR_CLOSED, "state": "ajar"})
    assert door.state == GarageDoorState.UNKNOWN
    assert "unknown garage door state ajar" in caplog.text


def test_garage_door_missing_id_raises():
    """A door entry with no id cannot be constructed."""
    with pytest.raises(TotalConnectError):
        TotalConnectGarageDoor({**DOOR_CLOSED, "id": None})


def test_garage_door_update_id_mismatch_raises():
    """_update() refuses data for a different door id than the one constructed."""
    door = TotalConnectGarageDoor(DOOR_CLOSED)
    with pytest.raises(TotalConnectError):
        door._update({**DOOR_CLOSED, "id": "DOOR2"})


def test_garage_door_update_empty_data_raises():
    """_update() refuses an empty update."""
    door = TotalConnectGarageDoor(DOOR_CLOSED)
    with pytest.raises(TotalConnectError):
        door._update({})
