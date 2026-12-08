"""Small helpers shared by the controller modules."""

import re
from dataclasses import dataclass
from importlib import metadata
from typing import Optional

from getmac import get_mac_address

_version_cache: str | None = None
_MAC_ADDRESS = re.compile(r"[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){5}")
_LOCALLY_ADMINISTERED_BIT = 0x02


@dataclass(frozen=True)
class MacAddresses:
    """
    The MAC addresses of LPC, lower case and colon separated.
    :param identity: The one Home Assistant knows the device by, also announced over mDNS.
    :param in_names: The one in the default names ``lpc-<MAC>`` and ``LPC - <MAC>``.
    """

    identity: str
    in_names: str


def get_version() -> str:
    """
    Return the version of the installed linux-peripherals-controller package.
    :return: The version from the package metadata, derived from the Git tags when the package was installed
        (see [tool.setuptools_scm] in pyproject.toml), or 'unknown' if the package is not installed.
    """
    global _version_cache

    if _version_cache is not None:
        return _version_cache

    try:
        _version_cache = metadata.version("linux-peripherals-controller")
    except metadata.PackageNotFoundError:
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


def resolve_mac_address(given: Optional[str]) -> MacAddresses:
    """
    The MAC addresses of LPC.
    :param given: MAC address from ``--mac-address`` (colon separated), None to take the one of the network interface with the
    default route.
    :return: The given one for both. Otherwise the one of the interface in the names and its :func:`own_mac_address` as identity,
    because LVA on the same machine is known by the MAC address of the interface.
    :raises ValueError: If the given one is not a MAC address, or the network interface has none.
    """
    if given:
        if not _MAC_ADDRESS.fullmatch(given):
            raise ValueError(f"Invalid MAC address: {given} (expected for example 02:00:00:00:00:01)")
        return MacAddresses(identity=given.lower(), in_names=given.lower())
    if not (mac_address := get_mac_address()):
        raise ValueError("No MAC address found on the network interface with the default route, set one with --mac-address")
    interface_mac = str(mac_address).lower()
    return MacAddresses(identity=own_mac_address(interface_mac), in_names=interface_mac)


def own_mac_address(interface_mac: str) -> str:
    """
    The MAC address of LPC for a network interface: the one of the interface with the locally administered bit flipped.
    :param interface_mac: MAC address of the interface, lower case and colon separated.
    :return: A MAC address that is never the one of the interface, the same on every start.
    """
    first, rest = interface_mac.split(":", 1)
    return f"{int(first, 16) ^ _LOCALLY_ADMINISTERED_BIT:02x}:{rest}"
