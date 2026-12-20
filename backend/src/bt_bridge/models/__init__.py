"""Data models for the BT bridge daemon."""

from bt_bridge.models.connection import BLEConnection, ClassicConnection
from bt_bridge.models.kiss import KISSCommand, KISSFrame, KISSParser
from bt_bridge.models.state import BridgeState, ConnectionState, ErrorEvent

__all__ = [
    "BLEConnection",
    "BridgeState",
    "ClassicConnection",
    "ConnectionState",
    "ErrorEvent",
    "KISSCommand",
    "KISSFrame",
    "KISSParser",
]
