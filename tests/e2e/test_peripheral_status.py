"""The status handshake with LVA, see "Bridge to LVA" in docs/behavior.md.

LPC reports its own status to LVA (``peripheral_status``) and shows no_home_assistant for every status of LVA but ``connected``.
"""

from .fake_lva import FakeLva
from .lpc import LpcProcess


async def test_lpc_logs_its_status_after_a_reconnect(fake_lva: FakeLva, lpc: LpcProcess) -> None:
    """LPC logs disconnected when it loses LVA, and started and connected after it connected again."""
    mark = lpc.log_mark()

    await fake_lva.drop_connections()
    await lpc.wait_for_log_line("Peripheral status: connected -> disconnected", mark)
    await fake_lva.wait_for_connection()
    await lpc.wait_for_log_line("Peripheral status: disconnected -> started", mark)
    await lpc.wait_for_log_line("Peripheral status: started -> connected", mark)


async def test_lva_starting_or_started_shows_no_home_assistant(fake_lva: FakeLva, lpc: LpcProcess) -> None:
    """Before LVA is connected to Home Assistant (status starting or started) the display shows no_home_assistant, like for disconnected."""
    mark = lpc.log_mark()

    await fake_lva.send_event("state", {"state": "listening"})
    await lpc.wait_for_display("listening", mark)
    await fake_lva.send_event("lva_status", {"status": "starting"})
    await lpc.wait_for_display("no_home_assistant", mark)
    step = lpc.log_mark()
    await fake_lva.send_event("lva_status", {"status": "connected"})
    await lpc.wait_for_display("listening", step)
    step = lpc.log_mark()
    await fake_lva.send_event("lva_status", {"status": "started"})
    await lpc.wait_for_display("no_home_assistant", step)

    assert lpc.displays_since(mark) == ["listening", "no_home_assistant", "listening", "no_home_assistant"]
