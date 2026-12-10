"""Jabra Speak 410: a USB speakerphone with four buttons and fixed LED states, over HID.

Taken from the Jabra example of LVA (``examples/Jabra Speak 410/main.py``), which was tried on the device. Not checked against a
specification of Jabra: the vendor id 0x0b0e, the bits of the reports and the quirks below come only from that example.

- Input report 0x03 (telephony): bit 0 hook switch (call button), bit 3 mute, bit 4 flash and bit 11 (both seen when the call
  button ends a call). Input report 0x01: bit 0 volume down, bit 1 volume up.
- Output report 0x03 (LEDs): bit 0 off hook, bit 1 speaker, bit 2 mute, bit 3 ring, bit 4 hold, bit 5 microphone, bit 6 ringer.
  Tried on the device (2026-11-30): off hook alone lights three LEDs green, a fully green ring does not exist. Off hook with speaker
  makes the three green LEDs blink, off hook with hold lights two green and blinks one. Off hook with mute or with microphone lights
  the whole ring red. Speaker or microphone without off hook light one white LED. Ringer without off hook plays a ring tone, so it
  is never set.
- The hook switch is a state the device toggles itself, so every change of it counts as one press of the call button. Right after
  a mute press the device reports a hook change that nobody pressed: such a change within 1 s after the mute button is ignored.

The device file reads the buttons itself (no GPIO) and shows the display functions with the fixed LED states instead of colors.
Home Assistant gets a switch per LED bit (not ringer), to try the states on the device: while one of them is on, the LEDs show
exactly the bits that are switched on instead of the display function.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Callable, List, Mapping, Optional, Tuple

from ..animation import DisplayState
from ..button_actions import PressAction, PressActions
from ..device_setup import ResolvedDevice
from ..device_types import ButtonSpec, DeviceType
from ..display import DisplayFunction
from ..drivers import DriverError, Drivers, HidWriter
from ..esphome.entities import Entity, SwitchEntity
from ..light import LightState
from .base import BaseDevice, DeviceCallbacks

_LOGGER = logging.getLogger(__name__)

VENDOR_ID = 0x0B0E
TELEPHONY_REPORT = 0x03
VOLUME_REPORT = 0x01
LED_REPORT = 0x03
SPURIOUS_HOOK_SECONDS = 1.0
BLINK_PERIOD_SECONDS = 0.5

_HOOK_SWITCH = 1 << 0
_MUTE = 1 << 3
_FLASH = 1 << 4
_CALL_END = 1 << 11
_VOLUME_DOWN = 1 << 0
_VOLUME_UP = 1 << 1

LED_OFF_HOOK = 1 << 0
LED_SPEAKER = 1 << 1
LED_MUTE = 1 << 2
LED_RING = 1 << 3
LED_HOLD = 1 << 4
LED_MICROPHONE = 1 << 5
LED_RED = LED_MUTE | LED_OFF_HOOK
LED_FLASHING = LED_RING | LED_OFF_HOOK
LED_GREEN_BLINKING = LED_SPEAKER | LED_OFF_HOOK
LED_GREEN_PARTLY_BLINKING = LED_HOLD | LED_OFF_HOOK
LED_SWITCHES: Mapping[str, int] = {
    "led_off_hook": LED_OFF_HOOK,
    "led_speaker": LED_SPEAKER,
    "led_mute": LED_MUTE,
    "led_ring": LED_RING,
    "led_hold": LED_HOLD,
    "led_microphone": LED_MICROPHONE,
}

# Three green LEDs while listening, the three blinking for the wake word and while it speaks, two green and one blinking while
# Home Assistant processes, flashing while a timer rings, the whole ring red when muted or on an error, off for a moment when
# Home Assistant rejects the wake word.
LED_STATES: Mapping[Optional[DisplayFunction], int] = {
    None: 0,
    DisplayFunction.WAKE_WORD: LED_GREEN_BLINKING,
    DisplayFunction.LISTENING: LED_OFF_HOOK,
    DisplayFunction.THINKING: LED_GREEN_PARTLY_BLINKING,
    DisplayFunction.TTS: LED_GREEN_BLINKING,
    DisplayFunction.ANNOUNCE: LED_GREEN_BLINKING,
    DisplayFunction.TIMER_RINGING: LED_FLASHING,
    DisplayFunction.TIMER_TIMEOUT: LED_FLASHING,
    DisplayFunction.MUTED: LED_RED,
    DisplayFunction.PIPELINE_ERROR: LED_RED,
    DisplayFunction.WAKE_WORD_REJECTED: 0,
    DisplayFunction.NO_CONNECTION: LED_RED,
    DisplayFunction.NO_HOME_ASSISTANT: LED_RED,
    DisplayFunction.VOLUME: 0,
    DisplayFunction.TIMER_ACTIVE: 0,
}
BLINKING = frozenset({DisplayFunction.PIPELINE_ERROR, DisplayFunction.NO_CONNECTION, DisplayFunction.NO_HOME_ASSISTANT})

DEVICE_TYPE = DeviceType(
    name="jabra_speak_410",
    description="Jabra Speak 410 (USB, vendor 0b0e): call, mute and volume buttons and fixed LED states over HID",
    buttons=(
        ButtonSpec("call", PressActions(single=PressAction.CONTEXT)),
        ButtonSpec("mute", PressActions(single=PressAction.MUTE)),
        ButtonSpec("volume_up", PressActions(single=PressAction.VOLUME_UP)),
        ButtonSpec("volume_down", PressActions(single=PressAction.VOLUME_DOWN)),
    ),
)


@dataclass(frozen=True)
class JabraInputs:
    """What the last reports said, to find the changes."""

    telephony: Optional[int] = None
    volume: int = 0
    last_mute_press: Optional[float] = None


ButtonEdges = Tuple[Tuple[str, bool], ...]


def decode_report(report: bytes, inputs: JabraInputs, now: float) -> Tuple[JabraInputs, ButtonEdges]:
    """
    Turn an input report into button edges.
    :param report: The report, its id first.
    :param inputs: What the reports before said.
    :param now: The current time in seconds.
    :return: The new inputs and the edges as (button name, down), in order. The call button gives a down and an up at once,
    because the device only reports the toggled hook state. The first telephony report only sets the state.
    """
    if len(report) >= 2 and report[0] == VOLUME_REPORT:
        bits = report[1]
        volume_edges = tuple((name, bool(bits & bit)) for name, bit in (("volume_up", _VOLUME_UP), ("volume_down", _VOLUME_DOWN)) if (bits ^ inputs.volume) & bit)
        return JabraInputs(inputs.telephony, bits, inputs.last_mute_press), volume_edges
    if len(report) >= 3 and report[0] == TELEPHONY_REPORT:
        bits = report[1] | report[2] << 8
        previous = inputs.telephony
        if previous is None:
            return JabraInputs(bits, inputs.volume, inputs.last_mute_press), ()
        edges: ButtonEdges = ()
        last_mute_press = inputs.last_mute_press
        if (bits ^ previous) & _MUTE:
            down = bool(bits & _MUTE)
            edges += (("mute", down),)
            if down:
                last_mute_press = now
        ended = (bits & ~previous) & (_FLASH | _CALL_END)
        hook_changed = (bits ^ previous) & _HOOK_SWITCH
        spurious = hook_changed and not ended and last_mute_press is not None and now - last_mute_press < SPURIOUS_HOOK_SECONDS
        if (hook_changed and not spurious) or ended:
            edges += (("call", True), ("call", False))
        return JabraInputs(bits, inputs.volume, last_mute_press), edges
    return inputs, ()


def led_report(display: DisplayState, now: float, switched_bits: int = 0) -> Tuple[int, int, int]:
    """
    The output report for what is to be shown.
    :param display: What is to be shown.
    :param now: The current time, for the blinking states.
    :param switched_bits: The LED bits switched on in Home Assistant, 0 for none.
    :return: The report: its id and the two bytes of LED bits. An error and a lost connection blink red every 0.5 s. While a LED
    bit is switched on, the report holds exactly the switched bits and the display function is not shown.
    """
    if switched_bits:
        return LED_REPORT, switched_bits & 0xFF, switched_bits >> 8
    bits = LED_STATES.get(display.function, 0)
    if display.function in BLINKING and (now - display.started_at) % BLINK_PERIOD_SECONDS >= BLINK_PERIOD_SECONDS / 2:
        bits = 0
    return LED_REPORT, bits & 0xFF, bits >> 8


class Device(BaseDevice):
    """The Jabra Speak 410: buttons and LEDs over HID instead of GPIO and an LED strip."""

    def __init__(self, device: ResolvedDevice, drivers: Drivers) -> None:
        super().__init__(device, drivers)
        self._hid: Optional[HidWriter] = None
        self._inputs = JabraInputs()
        self._last_report: Optional[Tuple[int, int, int]] = None
        self._switched_bits = 0
        self._display = DisplayState(None, None, LightState())

    def open(self, callbacks: DeviceCallbacks) -> None:
        """
        Open the speakerphone over HID.
        :param callbacks: What the device reports while it runs.
        :raises DriverError: If the device cannot be opened.
        """
        super().open(callbacks)
        try:
            self._hid = self.drivers.hid(VENDOR_ID, self._handle_report)
        except DriverError:
            self.close()
            raise
        self.keep(self._hid)

    def close(self) -> None:
        """Turn the LEDs off and release the device."""
        if self._hid is not None:
            self._hid.write(led_report(DisplayState(None, None, LightState()), 0.0))
            self._hid = None
        super().close()

    def draw(self, display: DisplayState, now: float) -> None:
        """
        Set the LED state of the display function, only when it changed.
        :param display: What is to be shown.
        :param now: The current time.
        """
        self._display = display
        self._write(led_report(display, now, self._switched_bits))

    def is_animated(self, display: DisplayState) -> bool:
        """True while an error or a lost connection blinks. While a LED bit is switched on, the frames write nothing new."""
        return display.function in BLINKING

    def entities(self, first_key: int) -> List[Entity]:
        """
        A switch per LED bit (not ringer), to try the LED states on the device. They are not stored, after a restart every LED bit
        is off.
        :param first_key: The key of the first switch.
        """
        return [
            SwitchEntity(first_key + index, name, "LED " + name.removeprefix("led_").replace("_", " "), self._switch_reader(bit), self._switch_writer(bit), "mdi:led-on")
            for index, (name, bit) in enumerate(LED_SWITCHES.items())
        ]

    def switch_led_bit(self, bit: int, on: bool) -> None:
        """
        Switch a LED bit on or off and show the result at once. With no bit left on, the display function returns.
        :param bit: One of the LED bits, ``LED_HOLD`` for example.
        :param on: True to switch the bit on.
        """
        self._switched_bits = self._switched_bits | bit if on else self._switched_bits & ~bit
        _LOGGER.debug("LED bits switched in Home Assistant: 0x%02x", self._switched_bits)
        self._write(led_report(self._display, time.monotonic(), self._switched_bits))

    def _write(self, report: Tuple[int, int, int]) -> None:
        if self._hid is not None and report != self._last_report:
            self._last_report = report
            self._hid.write(report)

    def _switch_reader(self, bit: int) -> Callable[[], bool]:
        return lambda: bool(self._switched_bits & bit)

    def _switch_writer(self, bit: int) -> Callable[[bool], None]:
        return lambda on: self.switch_led_bit(bit, on)

    def _handle_report(self, report: bytes) -> None:
        self._inputs, edges = decode_report(report, self._inputs, time.monotonic())
        for name, down in edges:
            self.report_button(name, down)
