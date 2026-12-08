"""Tests for pyhomeworks protocol parsing and commands."""

from unittest.mock import MagicMock

from pyhomeworks.pyhomeworks import (
    ACTIONS,
    HW_BUTTON_PRESSED,
    HW_LIGHT_CHANGED,
    HW_SCENE_CHANGED,
    Homeworks,
)


class TestActions:
    """Test the ACTIONS dict parsing."""

    def test_svs_in_actions(self):
        assert "SVS" in ACTIONS

    def test_svs_tuple_length(self):
        assert len(ACTIONS["SVS"]) == 4

    def test_svs_callback_type(self):
        assert ACTIONS["SVS"][0] == HW_SCENE_CHANGED

    def test_dl_still_works(self):
        assert len(ACTIONS["DL"]) == 3
        assert ACTIONS["DL"][0] == HW_LIGHT_CHANGED

    def test_kbp_still_works(self):
        assert len(ACTIONS["KBP"]) == 3
        assert ACTIONS["KBP"][0] == HW_BUTTON_PRESSED


class TestProcessReceivedData:
    """Test _process_received_data with real message formats."""

    def setup_method(self):
        self.callback = MagicMock()
        self.hw = Homeworks.__new__(Homeworks)
        self.hw._callback = self.callback

    def _process(self, data: str):
        self.hw._process_received_data(data.encode("utf-8"))

    def test_svs_preset_stopped(self):
        self._process("SVS, [01:06:03], 2, STOPPED")
        self.callback.assert_called_once_with(
            HW_SCENE_CHANGED, ["[01:06:03]", "2", "STOPPED"]
        )

    def test_svs_raise_moving(self):
        self._process("SVS, [01:06:03], R, MOVING")
        self.callback.assert_called_once_with(
            HW_SCENE_CHANGED, ["[01:06:03]", "R", "MOVING"]
        )

    def test_svs_close(self):
        self._process("SVS, [01:06:03], C, STOPPED")
        self.callback.assert_called_once_with(
            HW_SCENE_CHANGED, ["[01:06:03]", "C", "STOPPED"]
        )

    def test_svs_open(self):
        self._process("SVS, [01:06:03], o, STOPPED")
        self.callback.assert_called_once_with(
            HW_SCENE_CHANGED, ["[01:06:03]", "o", "STOPPED"]
        )

    def test_dl_message(self):
        self._process("DL, [01:01:00:02:04], 50")
        self.callback.assert_called_once_with(
            HW_LIGHT_CHANGED, ["[01:01:00:02:04]", 50]
        )

    def test_kbp_message(self):
        self._process("KBP, [01:04:10], 3")
        self.callback.assert_called_once_with(
            HW_BUTTON_PRESSED, ["[01:04:10]", 3]
        )

    def test_ignored_message(self):
        self._process("Dimmer level monitoring enabled")
        self.callback.assert_not_called()

    def test_unknown_message(self):
        self._process("SOMETHING_WEIRD, foo")
        self.callback.assert_not_called()


class TestCommands:
    """Test new command methods send correct strings."""

    def setup_method(self):
        self.hw = Homeworks.__new__(Homeworks)
        self.hw._socket = MagicMock()

    def _sent(self) -> str:
        args = self.hw._socket.send.call_args
        return args[0][0].decode("utf-8").rstrip("\r\n")

    def test_select_sivoia_scene(self):
        self.hw.select_sivoia_scene("[01:06:03]", "o")
        assert self._sent() == "SVSS, [01:06:03], o, 0"

    def test_select_sivoia_scene_with_delay(self):
        self.hw.select_sivoia_scene("[01:06:03]", "2", delay=5)
        assert self._sent() == "SVSS, [01:06:03], 2, 5"

    def test_request_sivoia_scene(self):
        self.hw.request_sivoia_scene("[01:06:03]")
        assert self._sent() == "RSVS, [01:06:03]"

    def test_cco_pulse(self):
        self.hw.cco_pulse("[01:03:02]", 1, 10)
        assert self._sent() == "CCOPULSE, [01:03:02], 1, 10"

    def test_cco_close(self):
        self.hw.cco_close("[01:03:02]", 3)
        assert self._sent() == "CCOCLOSE, [01:03:02], 3"

    def test_cco_open(self):
        self.hw.cco_open("[01:03:02]", 3)
        assert self._sent() == "CCOOPEN, [01:03:02], 3"

    def test_vacation_record(self):
        self.hw.vacation_record()
        assert self._sent() == "VMR"

    def test_vacation_playback(self):
        self.hw.vacation_playback()
        assert self._sent() == "VMP"

    def test_vacation_disable(self):
        self.hw.vacation_disable()
        assert self._sent() == "VMD"

    def test_vacation_state(self):
        self.hw.vacation_state()
        assert self._sent() == "VMS"

    def test_existing_fade_dim(self):
        self.hw.fade_dim(50.0, 1.0, 0.0, "[01:01:00:02:04]")
        assert self._sent() == "FADEDIM, 50, 1, 0, [01:01:00:02:04]"

    def test_existing_request_dimmer_level(self):
        self.hw.request_dimmer_level("[01:01:00:02:04]")
        assert self._sent() == "RDL, [01:01:00:02:04]"
