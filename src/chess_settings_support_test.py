import unittest

from chess_settings_support import SettingsControl


class FakeSettingsServer:
    def __init__(self):
        self.enabled = True


class FakeSettingsDisplay:
    def __init__(self):
        self.values = {}
        self.update_data_fun = None
        self.update_control_fun = None

    def set_update_data_fun(self, update_data_fun):
        self.update_data_fun = update_data_fun

    def set_update_control_fun(self, update_control_fun):
        self.update_control_fun = update_control_fun

    def set_val(self, name, value):
        self.values[name] = value


class SettingsControlTest(unittest.TestCase):
    def setUp(self):
        self.server = FakeSettingsServer()
        self.display = FakeSettingsDisplay()
        self.control = SettingsControl(
            settings_server=self.server,
            settings_display=self.display,
            settings_dict={"Enabled": {"attr": "enabled"}},
        )

    def test_initial_value_updates_and_restore(self):
        self.assertTrue(self.display.values["Enabled"])

        self.control.set_val("Enabled", False)
        self.assertFalse(self.server.enabled)
        self.assertFalse(self.display.values["Enabled"])

        self.control.restore_vals()
        self.assertTrue(self.server.enabled)
        self.assertTrue(self.display.values["Enabled"])

    def test_display_change_updates_server(self):
        self.display.update_data_fun("Enabled", False)

        self.assertFalse(self.server.enabled)


if __name__ == "__main__":
    unittest.main()