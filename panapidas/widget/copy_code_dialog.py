# copy_code_dialog.py
#
# Copyright 2026 Elton de Andrade Rodrigues
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, version 3.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
#
# SPDX-License-Identifier: GPL-3.0-only

from gi.repository import Adw, GObject, Gio, Gtk


@Gtk.Template(
    resource_path="/dev/eltonarodrigues/panapidas/widget/copy_code_dialog.ui"
)
class CopyCodeDialog(Adw.Dialog):
    __gtype_name__ = "CopyCodeDialog"

    __gsignals__ = {
        "send_to_clipboard": (GObject.SignalFlags.RUN_FIRST, None, ()),
    }

    response_body = Gtk.Template.Child()

    def __init__(self, command: str):
        super().__init__()
        self.command = command
        self.response_body.set_language("text")
        print(command)
        self.response_body.set_response(command)
        
    @Gtk.Template.Callback()
    def on_copy_code(self, _widget: Gtk.Button):
        clipboard = self.get_clipboard()
        clipboard.set(self.command)
        self.emit("send_to_clipboard")
        self.close()
