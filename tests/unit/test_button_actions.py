"""Unit tests for button_actions.py."""

import pytest

from linux_peripherals_controller.button_actions import PressAction, PressActions, PressDecision, decide_press_action, detection_for_actions
from linux_peripherals_controller.lva_protocol import COMMANDS, PRESS_TYPES, LvaMessage
from linux_peripherals_controller.lva_status import LvaStatus
from linux_peripherals_controller.press_detection import REPEAT_AFTER_SECONDS

IDLE = LvaStatus(lva_status="connected", state="idle", muted=False, timer_status="idle")
ASSIGNED = [action for action in PressAction if action != PressAction.NONE]


def with_status(**changes):
    return LvaStatus(**{**IDLE.__dict__, **changes})


def decide(actions, press="single", **overrides):
    values = {"status": IDLE, "link": True, "lock": False, **overrides}
    return decide_press_action(actions, press, values["status"], values["link"], values["lock"])


def names(action, press="single", **overrides):
    return [command.name for command in decide(PressActions(**{press: action}), press, **overrides).commands]


class TestContext:
    def test_starts_listening_when_idle(self):
        assert names(PressAction.CONTEXT) == ["listening_start"]

    @pytest.mark.parametrize("state", ["listening", "speech_detected", "thinking", "tts", "announce"])
    def test_stops_a_running_pipeline(self, state):
        assert names(PressAction.CONTEXT, status=with_status(state=state)) == ["listening_stop"]

    def test_starts_listening_during_the_wake_sound(self):
        assert names(PressAction.CONTEXT, status=with_status(state="wake_word")) == ["listening_start"]

    @pytest.mark.parametrize("state", ["idle", "tts"])
    def test_stops_a_ringing_timer_first(self, state):
        assert names(PressAction.CONTEXT, status=with_status(timer_status="ringing", state=state)) == ["timer_stop"]

    def test_a_second_press_stops_the_reply_after_the_timer(self):
        ringing = with_status(timer_status="ringing", state="tts")
        assert names(PressAction.CONTEXT, status=ringing) == ["timer_stop"]
        assert names(PressAction.CONTEXT, status=with_status(timer_status="idle", state="tts")) == ["listening_stop"]


class TestActions:
    @pytest.mark.parametrize("action", ["listening_start", "listening_stop", "volume_up", "volume_down", "volume_silent", "timer_stop"])
    @pytest.mark.parametrize("press", PRESS_TYPES)
    def test_the_action_sends_its_command_on_every_press_type(self, action, press):
        assert names(PressAction(action), press) == [action]

    @pytest.mark.parametrize("muted,command", [(False, "muted_on"), (True, "muted_off"), (None, "muted_on")])
    def test_mute_toggles(self, muted, command):
        assert names(PressAction.MUTE, status=with_status(muted=muted)) == [command]

    @pytest.mark.parametrize("press", PRESS_TYPES)
    def test_none_sends_nothing(self, press):
        assert decide(PressActions(), press).commands == ()

    def test_each_press_type_has_its_own_action(self):
        actions = PressActions(PressAction.CONTEXT, PressAction.MUTE, PressAction.VOLUME_SILENT, PressAction.TIMER_STOP)
        assert [decide(actions, press).commands[0].name for press in PRESS_TYPES] == ["listening_start", "muted_on", "volume_silent", "timer_stop"]

    @pytest.mark.parametrize("action", ASSIGNED)
    def test_every_command_exists(self, action):
        assert set(names(action)) <= COMMANDS

    def test_repeat_does_what_the_single_press_does(self):
        assert decide(PressActions(single=PressAction.VOLUME_UP), "repeat").commands == (LvaMessage("volume_up"),)


class TestReport:
    @pytest.mark.parametrize("action", list(PressAction))
    @pytest.mark.parametrize("press", PRESS_TYPES)
    @pytest.mark.parametrize("link,lock", [(True, False), (False, False), (True, True)])
    def test_every_press_is_reported(self, action, press, link, lock):
        assert decide(PressActions(**{press: action}), press, link=link, lock=lock).report_to_ha is True

    def test_repeat_is_not_a_press(self):
        assert decide(PressActions(single=PressAction.VOLUME_UP), "repeat").report_to_ha is False

    @pytest.mark.parametrize("action", ASSIGNED)
    def test_nothing_is_sent_to_lva_without_a_connection(self, action):
        assert decide(PressActions(single=action), link=False).commands == ()

    @pytest.mark.parametrize("press", [*PRESS_TYPES, "repeat"])
    def test_nothing_is_sent_to_lva_while_the_child_lock_is_on(self, press):
        actions = PressActions(*[PressAction.VOLUME_UP] * 4)
        assert decide(actions, press, lock=True) == PressDecision(f"{press} press (volume_up) not sent to LVA: the child lock is on", (), press != "repeat")


class TestReason:
    def test_names_the_action_and_the_command(self):
        assert decide(PressActions(single=PressAction.CONTEXT)).reason == "single press (context): listening_start"

    def test_without_an_action(self):
        assert decide(PressActions(), "long").reason == "long press has no action"


class TestDetection:
    @pytest.mark.parametrize("action", [PressAction.VOLUME_UP, PressAction.VOLUME_DOWN])
    def test_a_volume_single_press_repeats_after_half_a_second(self, action):
        assert detection_for_actions(PressActions(single=action)).repeat_after == REPEAT_AFTER_SECONDS == 0.5

    def test_a_long_press_action_replaces_the_repeat(self):
        assert detection_for_actions(PressActions(single=PressAction.VOLUME_UP, long=PressAction.MUTE)).repeat_after is None

    @pytest.mark.parametrize("action", [PressAction.NONE, PressAction.CONTEXT, PressAction.MUTE])
    def test_other_buttons_do_not_repeat(self, action):
        assert detection_for_actions(PressActions(single=action)).repeat_after is None
