"""Small helpers shared by the controller modules."""

import re
from importlib import metadata
from pathlib import Path
from typing import Optional

from getmac import get_mac_address

_version_cache: str | None = None
_MAC_ADDRESS = re.compile(r"[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){5}")


def get_version() -> str:
    """
    Read the version from the version.txt file in the project root.
    :return: The version from version.txt or 'unknown' if the file does not exist or cannot be read.
    """
    global _version_cache

    if _version_cache is not None:
        return _version_cache

    version_file = Path(__file__).parent.parent / "version.txt"
    try:
        _version_cache = version_file.read_text(encoding="utf-8").strip() or "unknown"
    except OSError:
        _version_cache = "unknown"

    return _version_cache


def get_esphome_version() -> str:
    """
    The version of the installed aioesphomeapi package, told to Home Assistant as the ESPHome version.
    :return: The version, or 'unknown' if it cannot be read.
    """
    try:
        return metadata.version("aioesphomeapi")
    except metadata.PackageNotFoundError:
        return "unknown"


def resolve_mac_address(given: Optional[str]) -> str:
    """
    The MAC address LPC is known by in Home Assistant.
    :param given: MAC address from ``--mac-address`` (colon separated), None to take the one of the network interface with the
    default route.
    :return: The MAC address in lower case, colon separated.
    :raises ValueError: If the given one is not a MAC address, or the network interface has none.
    """
    if given:
        if not _MAC_ADDRESS.fullmatch(given):
            raise ValueError(f"Invalid MAC address: {given} (expected for example 02:00:00:00:00:01)")
        return given.lower()
    if not (mac_address := get_mac_address()):
        raise ValueError("No MAC address found on the network interface with the default route, set one with --mac-address")
    return str(mac_address).lower()
