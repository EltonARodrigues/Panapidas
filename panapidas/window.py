# window.py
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

from gi.repository import Adw, Gio, Gtk, GObject

from panapidas.model.env_object import EnvObject, ActiveEnvs
from panapidas.widget.request_sidebar import RequestSidebar
from panapidas.page.response_view_page import ResponseViewPage
from panapidas.page.request_page import RequestPage
from panapidas.page.env_page import EnvPage
from panapidas.page.env_config_page import EnvConfigPage
from panapidas.model.requests import Request


@Gtk.Template(resource_path="/dev/eltonarodrigues/panapidas/window.ui")
class PanapidasWindow(Adw.ApplicationWindow):
    __gtype_name__ = "PanapidasWindow"

    __gsignals__ = {
        "save-env-signal": (GObject.SIGNAL_RUN_FIRST, GObject.TYPE_NONE, (object,)),
        "save-request-signal": (GObject.SIGNAL_RUN_FIRST, GObject.TYPE_NONE, ()),
        "notify-signal": (GObject.SIGNAL_RUN_FIRST, GObject.TYPE_NONE, (str,))
    }

    split_view = Gtk.Template.Child()
    page_navigation_view = Gtk.Template.Child()
    no_env_group_env = Gtk.Template.Child()
    env_group_dropdown = Gtk.Template.Child()
    request_layout = Gtk.Template.Child()
    env_config_layout = Gtk.Template.Child()
    content_request = Gtk.Template.Child()
    save_request_button = Gtk.Template.Child()
    toast_overlay_status = Gtk.Template.Child()
    empty_status_page = Gtk.Template.Child()

    def __init__(self, group_list_model: Gtk.TreeListModel, envs_store: Gio.ListStore, **kwargs):
        super().__init__(**kwargs)

        self.request_selected = None
        self.request_id_selected = None

        self.connect("notify-signal", lambda _, msg: self.show_toast(msg))

        self.activeEnv = ActiveEnvs()

        if (envs_store.get_n_items() == 0):
            self.env_group_dropdown.set_visible(False)
            self.no_env_group_env.set_visible(True)

        self.env_store = envs_store
        self.env_store.connect("items-changed", self._on_env_changed)
        self._load_env_dropdown()

        self.env_layout = EnvPage(env_store=self.env_store)
        self.env_layout.connect("env-selected", self._on_env_selected)
        self.env_layout.connect("env-saved", self.on_save, 'env')

        self.env_config_layout.connect("env-saved", self.on_save, 'env')

        self.request_pages = {}
        self.save_request_button.set_visible(False)

        group_list_model.connect("items-changed", self._on_list_model_change)

        sidebar = RequestSidebar(group_list_model)
        self.split_view.set_sidebar(sidebar)
        sidebar.connect("request-selected", self.on_request_selected)

        action = Gio.SimpleAction.new('env_page', None)
        action.connect('activate', self._on_open_envs)

        self.add_action(action)

    def _on_env_changed(self, store: Gio.ListStore, _position: int, _removed: int, _added: int):
        if store.get_n_items() <= 0:
            self.env_group_dropdown.set_visible(False)
            self.no_env_group_env.set_visible(True)
        else:
            self.env_group_dropdown.set_visible(True)
            self.no_env_group_env.set_visible(False)
    
    def _on_open_envs(self, _action: Gio.SimpleAction, _target):
        self.page_navigation_view.push(self.env_layout)

    def _load_env_dropdown(self):
        self.env_group_dropdown.set_expression(
            Gtk.ClosureExpression.new(
                GObject.TYPE_STRING,
                lambda item: item.name if item else "",
                [],
            )
        )
        self.env_group_dropdown.set_model(Gtk.SingleSelection.new(self.env_store))

    @Gtk.Template.Callback()
    def on_env_group_selected(self, dropdown: Gtk.DropDown, _: GObject):
        env_group = dropdown.get_selected_item()

        if env_group:
            self.activeEnv.initialize(env_group.id, env_group.name, env_group.envs)
        else:
            self.activeEnv.initialize(None, None, [])

        if self.request_selected:
            self.request_selected.on_change_env(env_group)

    @Gtk.Template.Callback()
    def on_save(self, _, object = None, type: str = "request"):
        if type == "request":
            self.emit("save-request-signal")
            return

        if type == "env":
            self._load_env_dropdown()
            self.emit("save-env-signal", object)

    def show_toast(self, msg: str):
        toast = Adw.Toast.new(msg)
        toast.set_timeout(2)
        self.toast_overlay_status.add_toast(toast)

    def _on_env_selected(self, widget: EnvPage, env_object):
        self.env_config_layout.set_env(env_object)
        self.page_navigation_view.push(self.env_config_layout)

    def _on_expand_response_clicked(self, _page: RequestPage, response_text: str, language_name: str):
        response_page = ResponseViewPage(response_text, language_name)
        self.page_navigation_view.push(response_page)

    def on_request_selected(self, sidebar: RequestSidebar, request: Request):
        if request.id not in self.request_pages:
            self.request_pages[request.id] = RequestPage(request)
            self.request_pages[request.id].connect("expand-response", self._on_expand_response_clicked)

        self.request_layout.set_title(request.name)
        self.save_request_button.set_visible(True)
        self.request_selected = self.request_pages[request.id]
        self.request_id_selected = request.id
        self.content_request.set_content(self.request_pages[request.id])
        self.page_navigation_view.pop_to_tag("request_layout")

    def _on_list_model_change(
        self, list_model: Gtk.TreeListModel, position: int, removed: int, added: int
    ):
        if removed > 0:
            actual_ids = [item.get_item().id for item in list_model]

            pages_ids = self.request_pages.keys()
            removed_ids = list(set(pages_ids).difference(actual_ids))

            for request_id in removed_ids:
                self.request_pages[request_id].unparent()
                self.request_pages.pop(request_id, None)

                if request_id == self.request_id_selected:
                    self.content_request.set_content(self.empty_status_page)
                    self.request_layout.set_title("Request")
