# response_details_page.py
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

from gi.repository import Adw, Gtk

from panapidas.widget.body_source_view import BodySourceView


@Gtk.Template(
    resource_path="/dev/eltonarodrigues/panapidas/page/response_view_page.ui"
)
class ResponseViewPage(Adw.NavigationPage):
    __gtype_name__ = "ResponseViewPage"

    response_body = Gtk.Template.Child()

    def __init__(self, text: str, type: str):
        super().__init__()
        self.response_body.set_language(type)
        self.response_body.set_response(text)