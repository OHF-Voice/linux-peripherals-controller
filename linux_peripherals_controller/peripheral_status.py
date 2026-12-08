"""Status of LPC towards LVA (status handshake of the peripheral API version 2).

LPC and LVA tell each other their status: ``starting``, ``started``, ``connected`` or ``disconnected``. After every (re)connect
LPC reports ``started``, then everything it reports after a connect (the hardware mute), then ``connected``. The functions only
decide which messages are sent, the controller sends them.
"""

from __future__ import annotations

from enum import Enum
from typing import Tuple

from .lva_protocol import LvaMessage


class PeripheralStatus(str, Enum):
    """Status of LPC as it reports it to LVA."""

    STARTING = "starting"
    STARTED = "started"
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"


def status_message(status: PeripheralStatus) -> LvaMessage:
    """
    The event that reports a status to LVA.
    :param status: The status of LPC.
    """
    return LvaMessage("peripheral_status", {"status": status.value})


def connect_messages(reports: Tuple[LvaMessage, ...]) -> Tuple[LvaMessage, ...]:
    """
    The messages for LVA after a (re)connect, in the order they are sent.
    :param reports: What LPC reports after every connect, for example the hardware mute.
    :return: ``started``, the reports, then ``connected``.
    """
    return (status_message(PeripheralStatus.STARTED), *reports, status_message(PeripheralStatus.CONNECTED))
