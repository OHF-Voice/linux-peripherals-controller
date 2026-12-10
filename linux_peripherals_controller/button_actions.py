"""What a press of a button does: the action that is assigned to its press type.

Every button has an action for each press type. The action controls the assistant (commands for LVA), and independent of it every
press is reported to Home Assistant. The functions take everything they need as parameters and return the decision, they send
nothing.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Optional, Tuple

from .lva_protocol import PRESS_TYPES, LvaMessage
from .lva_status import LvaStatus
from .press_detection import REPEAT_AFTER_SECONDS, DetectionConfig

_BUSY_STATES = ("listening", "speech_detected", "thinking", "tts", "announce")


class PressAction(StrEnum):
    """What can be assigned to a press type of a button."""

    NONE = "none"
    CONTEXT = "context"
    LISTENING_START = "listening_start"
    LISTENING_STOP = "listening_stop"
    MUTE = "mute"
    VOLUME_UP = "volume_up"
    VOLUME_DOWN = "volume_down"
    VOLUME_SILENT = "volume_silent"
    TIMER_STOP = "timer_stop"


_REPEATING_ACTIONS = (PressAction.VOLUME_UP, PressAction.VOLUME_DOWN)


@dataclass(frozen=True)
class PressActions:
    """The actions of one button, one per press type."""

    single: PressAction = PressAction.NONE
    double: PressAction = PressAction.NONE
    triple: PressAction = PressAction.NONE
    long: PressAction = PressAction.NONE


@dataclass(frozen=True)
class PressDecision:
    """The decision for one press."""

    reason: str
    commands: Tuple[LvaMessage, ...] = ()
    report_to_ha: bool = False


def decide_press_action(actions: PressActions, press: str, status: LvaStatus, link_connected: bool, child_lock: bool) -> PressDecision:
    """
    Decide what a press of a button does.
    :param actions: The actions of the button.
    :param press: ``single``, ``double``, ``triple``, ``long`` or ``repeat``.
    :param status: The status of LVA.
    :param link_connected: True while LPC is connected to LVA.
    :param child_lock: True while the child lock is on.
    :return: The commands for LVA and whether the press is reported to Home Assistant. ``reason`` says why, for the log.

    The two destinations are independent. Every press (not ``repeat``) is reported to Home Assistant, whatever the action, the
    child lock or the connection to LVA. ``repeat`` does what the single press does. Nothing is sent to LVA while the child lock
    is on or LPC is not connected to it.
    """
    report = press in PRESS_TYPES
    action: PressAction = getattr(actions, press if report else "single")
    if child_lock:
        return PressDecision(f"{press} press ({action}) not sent to LVA: the child lock is on", report_to_ha=report)
    if not link_connected:
        return PressDecision(f"{press} press ({action}) not sent to LVA: not connected to LVA", report_to_ha=report)

    command = _command(action, status)
    if command is None:
        return PressDecision(f"{press} press has no action", report_to_ha=report)
    return PressDecision(f"{press} press ({action}): {command.name}", (command,), report_to_ha=report)


def detection_for_actions(actions: PressActions) -> DetectionConfig:
    """
    How the presses of a button with these actions are told apart.
    :param actions: The actions of the button.
    :return: A button repeats while it is held if its single press changes the volume and its long press has no action.
    """
    if actions.single in _REPEATING_ACTIONS and actions.long == PressAction.NONE:
        return DetectionConfig(repeat_after=REPEAT_AFTER_SECONDS)
    return DetectionConfig()


def _command(action: PressAction, status: LvaStatus) -> Optional[LvaMessage]:
    if action == PressAction.NONE:
        return None
    if action == PressAction.MUTE:
        return LvaMessage("muted_off" if status.muted else "muted_on")
    if action == PressAction.CONTEXT:
        if status.timer_status == "ringing":
            return LvaMessage("timer_stop")
        if status.state in _BUSY_STATES:
            return LvaMessage("listening_stop")
        return LvaMessage("listening_start")
    # Every other action is named like the command it sends
    return LvaMessage(action.value)
