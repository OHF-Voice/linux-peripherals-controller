"""Unit tests for util.py."""

import tomllib
from pathlib import Path

import pytest

from linux_peripherals_controller import util


def test_get_version_is_the_version_of_the_package(monkeypatch):
    monkeypatch.setattr(util, "_version_cache", None)
    monkeypatch.setattr(util.metadata, "version", lambda name: "1.2.3" if name == "linux-peripherals-controller" else pytest.fail(name))

    assert util.get_version() == "1.2.3"


def test_get_version_without_the_package_is_unknown(monkeypatch):
    def missing(name):
        raise util.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(util, "_version_cache", None)
    monkeypatch.setattr(util.metadata, "version", missing)

    assert util.get_version() == "unknown"


def test_get_version_is_cached(monkeypatch):
    monkeypatch.setattr(util, "_version_cache", "1.2.3")
    monkeypatch.setattr(util.metadata, "version", pytest.fail)

    assert util.get_version() == "1.2.3"


def test_get_esphome_version_is_the_version_of_aioesphomeapi():
    assert util.get_esphome_version() == _pinned_aioesphomeapi_version()


def test_get_esphome_version_without_the_package_is_unknown(monkeypatch):
    def missing(name):
        raise util.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(util.metadata, "version", missing)
    assert util.get_esphome_version() == "unknown"


def test_resolve_mac_address_takes_the_given_one_in_lower_case(monkeypatch):
    monkeypatch.setattr(util, "get_mac_address", lambda: pytest.fail("the interface must not be read"))
    assert util.resolve_mac_address("02:AB:00:00:00:01") == util.MacAddresses(identity="02:ab:00:00:00:01", in_names="02:ab:00:00:00:01")


@pytest.mark.parametrize("given", ["02-00-00-00-00-01", "02:00:00:00:00", "02:00:00:00:00:0g", "0200000000 01"])
def test_resolve_mac_address_refuses_what_is_no_mac_address(given):
    with pytest.raises(ValueError, match="Invalid MAC address"):
        util.resolve_mac_address(given)


def test_resolve_mac_address_names_with_the_interface_and_identifies_with_its_own(monkeypatch):
    monkeypatch.setattr(util, "get_mac_address", lambda: "4C:77:CB:D4:BC:00")
    assert util.resolve_mac_address(None) == util.MacAddresses(identity="4e:77:cb:d4:bc:00", in_names="4c:77:cb:d4:bc:00")


@pytest.mark.parametrize(
    ("interface_mac", "own"),
    [("4c:77:cb:d4:bc:00", "4e:77:cb:d4:bc:00"), ("02:42:ac:11:00:02", "00:42:ac:11:00:02"), ("ff:ff:ff:ff:ff:ff", "fd:ff:ff:ff:ff:ff")],
)
def test_own_mac_address_flips_the_locally_administered_bit(interface_mac, own):
    assert util.own_mac_address(interface_mac) == own


def test_own_mac_address_of_the_own_one_is_the_interface_one():
    assert util.own_mac_address(util.own_mac_address("4c:77:cb:d4:bc:00")) == "4c:77:cb:d4:bc:00"


def test_resolve_mac_address_without_one_on_the_interface_fails(monkeypatch):
    monkeypatch.setattr(util, "get_mac_address", lambda: None)
    with pytest.raises(ValueError, match="set one with --mac-address"):
        util.resolve_mac_address(None)


def _pinned_aioesphomeapi_version() -> str:
    """Return the aioesphomeapi version pinned in pyproject.toml."""
    pyproject = tomllib.loads((Path(__file__).parents[2] / "pyproject.toml").read_text(encoding="utf-8"))
    dependencies: list[str] = pyproject["project"]["dependencies"]
    return next(dep.split("==", 1)[1] for dep in dependencies if dep.startswith("aioesphomeapi=="))
