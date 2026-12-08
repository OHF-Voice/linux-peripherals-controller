"""Unit tests for peripheral_status.py."""

from linux_peripherals_controller.lva_protocol import LvaMessage, build_message
from linux_peripherals_controller.peripheral_status import PeripheralStatus, connect_messages, status_message


def test_status_message():
    assert status_message(PeripheralStatus.STARTED) == LvaMessage("peripheral_status", {"status": "started"})


def test_status_is_sent_as_an_event():
    assert build_message("peripheral_status", {"status": "connected"}) == '{"event": "peripheral_status", "data": {"status": "connected"}}'


def test_connect_messages_put_the_reports_between_started_and_connected():
    report = LvaMessage("hardware_mute_type", {"type": "none"})
    assert connect_messages((report,)) == (status_message(PeripheralStatus.STARTED), report, status_message(PeripheralStatus.CONNECTED))


def test_connect_messages_without_reports():
    assert connect_messages(()) == (status_message(PeripheralStatus.STARTED), status_message(PeripheralStatus.CONNECTED))
