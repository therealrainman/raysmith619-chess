"""Project-local support for the chess settings window."""

import wx


class SettingsControl:
    def __init__(self, settings_server=None, settings_display=None,
                 settings_dict=None, control_prefix=None,
                 update_report=None):
        self.settings_server = settings_server
        self.settings_display = settings_display
        self.settings_dict = settings_dict or {}
        self.control_prefix = control_prefix
        self.update_report = update_report
        self._saved_values = {}
        self._undo_values = {}
        self._redo_values = {}

        previous_data_fun = getattr(settings_display, "update_data_fun", None)
        previous_control_fun = getattr(settings_display, "update_control_fun", None)

        def update_data(name, value):
            self.set_val(name, value, update_display=False)
            if previous_data_fun is not None:
                previous_data_fun(name, value)

        def update_control(name):
            if name == "Save":
                self.save_vals()
            elif name == "Restore":
                self.restore_vals()
            elif name == "Undo":
                self.restore_vals()
            if previous_control_fun is not None:
                previous_control_fun(name)

        if settings_display is not None:
            settings_display.set_update_data_fun(update_data)
            settings_display.set_update_control_fun(update_control)
            for name in self.settings_dict:
                try:
                    self._set_display_val(name, self.get_val(name))
                except (KeyError, AttributeError):
                    continue
        self.save_vals()

    def get_val(self, name):
        setting = self.settings_dict[name]
        if "get_fun" in setting:
            return setting["get_fun"]()
        return getattr(self.settings_server, setting["attr"])

    def set_val(self, name, value, update_display=True):
        setting = self.settings_dict[name]
        old_value = self.get_val(name)
        if old_value != value:
            self._undo_values = self._snapshot_values()
            self._redo_values = {}
        if "set_fun" in setting:
            setting["set_fun"](value)
        else:
            setattr(self.settings_server, setting["attr"], value)
        if update_display and self.settings_display is not None:
            self._set_display_val(name, value)
        if self.update_report is not None:
            self.update_report(name, value)
        return value

    def _set_display_val(self, name, value):
        data_panel = getattr(self.settings_display, "data_panel", None)
        if data_panel is not None:
            return data_panel.set_name_val(name, value)
        return self.settings_display.set_val(name, value)

    def _snapshot_values(self):
        return {
            name: self.get_val(name)
            for name, setting in self.settings_dict.items()
            if not setting.get("__not_data__", False)
        }

    def save_vals(self):
        self._saved_values = self._snapshot_values()
        return self._saved_values.copy()

    def restore_vals(self):
        for name, value in self._saved_values.items():
            self.set_val(name, value)

    def on_close(self):
        return None


class SettingsDisplay:
    def __init__(self, update_data_fun=None, update_control_fun=None):
        self.update_data_fun = update_data_fun
        self.update_control_fun = update_control_fun

    def _update_data_fun(self, name, value):
        if self.update_data_fun is not None:
            self.update_data_fun(name, value)

    def set_update_data_fun(self, update_data_fun):
        self.update_data_fun = update_data_fun

    def set_update_control_fun(self, update_control_fun):
        self.update_control_fun = update_control_fun

    def _update_control_fun(self, name):
        if self.update_control_fun is not None:
            self.update_control_fun(name)


class SettingsDisplayBase(wx.Frame):
    def __init__(self, parent=None, title=None, size=None,
                 data_panel_type=None, control_panel_type=None,
                 update_data_fun=None, update_control_fun=None,
                 onclose=None):
        if title is None:
            title = "Settings"
        if size is None:
            size = wx.Size(400, 400)
        super().__init__(parent, title=title, size=size)
        self.update_data_fun = update_data_fun
        self.update_control_fun = update_control_fun
        self._caller_onclose = onclose

        self.data_panel = data_panel_type(
            self, title="Data", size=size,
            update_data_fun=self._update_data)
        self.control_panel = control_panel_type(
            self, title="Controls", size=size,
            update_control_fun=self._update_control)

        main_sizer = wx.BoxSizer(wx.VERTICAL)
        main_sizer.Add(self.data_panel, 1, wx.EXPAND)
        main_sizer.Add(self.control_panel, 0, wx.EXPAND)
        self.SetSizer(main_sizer)
        main_sizer.Fit(self)

    def _update_data(self, name, value):
        if self.update_data_fun is not None:
            self.update_data_fun(name, value)

    def _update_control(self, name):
        if self.update_control_fun is not None:
            self.update_control_fun(name)

    def set_update_data_fun(self, update_data_fun):
        self.update_data_fun = update_data_fun

    def set_update_control_fun(self, update_control_fun):
        self.update_control_fun = update_control_fun

    def set_val(self, name, value, update_display=True):
        if update_display:
            return self.data_panel.set_name_val(name, value)

    def onclose(self, event=None):
        if self._caller_onclose is not None:
            self._caller_onclose()
        if event is not None and hasattr(event, "Skip"):
            event.Skip()