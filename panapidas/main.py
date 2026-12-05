# main.py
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

import sys

from gettext import gettext as _

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("GtkSource", "5")

from gi.repository import Gtk, Gio, Adw, GLib, GObject, GtkSource, Gdk

from panapidas.page.preferences.preferences_page import PreferencesPage
from panapidas.widget.delete_dialog import DeleteDialog
from panapidas.widget.import_dialog import ImportDialog
from panapidas.request.secret_manager import SecretManager
from panapidas.request.import_collection import ImportCollection
from panapidas.model.requests import Request, RequestGroup, RequestItem
from panapidas.model.env_object import ActiveEnvs, EnvObject
from panapidas.data_management import DataManagement
from panapidas.window import PanapidasWindow
from panapidas.utils.logger import logger
from panapidas import const

class PanapidasApplication(Adw.Application):
    """The main application singleton class."""

    def __init__(self):
        super().__init__(
            application_id=const.APP_ID,
            flags=Gio.ApplicationFlags.DEFAULT_FLAGS,
            resource_base_path="/dev/eltonarodrigues/panapidas",
        )

        GtkSource.init()

        self.dataManagement = DataManagement()

        self.env_groups = self.dataManagement.load_envs()

        self.secret_manager = SecretManager()

        self.envs_store = Gio.ListStore.new(EnvObject)
        self.secret_manager.load_envs(
            {},
            on_result= self._config_envs,
        )

        request_group = self.dataManagement.load_requests()
        self.request_group_store = Gio.ListStore.new(RequestItem)
        self.request_group_store.splice(0, 0, additions=request_group.children)
        self.group_list_model = Gtk.TreeListModel.new(
            self.request_group_store, False, False, self.create_child_model
        )

        self.create_action("quit", lambda *_: self.quit(), None, ["<control>q"])
        self.create_action("about", self.on_about_action)
        self.create_action("import", self.on_import_action)
        self.create_action("preferences", self.on_preferences_action)
        self.create_action("create_folder", self.on_create)
        self.create_action("create_request", self.on_create)
        self.create_action(
            "create-sub-folder", self.on_create, GLib.VariantType.new("s")
        )
        self.create_action(
            "create-sub-request", self.on_create, GLib.VariantType.new("s")
        )
        self.create_action("delete-item", self.on_delete, GLib.VariantType.new("s"))
        self.create_action(
            "rename-item",
            self.on_rename,
            GLib.VariantType.new_tuple([GLib.VariantType("s"), GLib.VariantType("s")]),
        )

        self.win = None

    def _config_envs(self, envs: list[EnvObject], _):
        env_objects = []

        for group in self.env_groups.items():
            if group[0] in envs:
                env_objects.append(EnvObject(id=group[0], name=group[1], envs_map=envs[group[0]]))
            else:
                env_objects.append(EnvObject(id=group[0], name=group[1], envs_map=[]))

        self.envs_store.splice(0, 0, additions=env_objects)

    def create_child_model(self, item):
        item_type = GObject.type_name(item.__gtype__)
        if item_type == "RequestGroup":
            return item.children

    def on_save_requests(self, _window: PanapidasWindow, send_notification):
        self.dataManagement.save_requests(self.request_group_store)
        send_notification(_("Request saved!"))

    def on_save_envs(self, _window: PanapidasWindow, env_object: EnvObject, send_notification):

        if env_object.id not in self.env_groups.keys():
            self.env_groups[env_object.id] = env_object.name
        else:
            self.env_groups[env_object.id] = env_object.name

        self.dataManagement.save_envs(self.envs_store)

        if env_object.status == "DELETED":
            def on_group_deleted(success: bool):
                if success:
                    send_notification(_("Environment Group deleted!"))
                    del self.env_groups[env_object.id]
                else:
                    send_notification(_("Failed to delete environment group"))

                active_env = ActiveEnvs()
                if active_env.id == env_object.id:
                    active_env.initialize(None, None, [])

            self.secret_manager.delete_secret(
                {"group_id": env_object.id},
                callback=on_group_deleted,
            )
            return

        pending_ops = [
            ("delete", env) for env in env_object.dict_envs
            if env["status"] == "DELETED"
        ] + [
            ("save", env) for env in env_object.dict_envs
            if env["status"] == "UPDATED"
        ]

        if not pending_ops:
            return

        failures = []

        def run_next(index: int):
            if index >= len(pending_ops):
                if failures:
                    send_notification(
                        _("Some variables failed to sync: {names}").format(
                            names=", ".join(failures)
                        )
                    )
                else:
                    send_notification(_("Environment updated successfully"))
                self.envs_store.remove_all()
                self.secret_manager.load_envs(
                    {},
                    on_result= self._config_envs,
                )
                return

            op, env = pending_ops[index]

            def make_callback(env=env):
                def callback(success: bool):
                    if not success:
                        failures.append(env["key"])
                    GLib.idle_add(run_next, index + 1)
                return callback

            if op == "delete":
                self.secret_manager.delete_secret(
                    {
                        "var_id": str(env["id"]),
                        "group_id": env_object.id,
                        "variable": env["key"],
                    },
                    callback=make_callback(),
                )
            else:
                self.secret_manager.save(
                    env["key"],
                    env["value"],
                    {
                        "var_id": str(env["id"]),
                        "group_id": env_object.id,
                        "variable": env["key"],
                    },
                    callback=make_callback(),
                )

        run_next(0)

    def do_activate(self):
        """Called when the application is activated.

        We raise the application's main window, creating it if
        necessary.
        """
        logger.info("teste 123")

        win = self.props.active_window
        if not win:
            self.win = PanapidasWindow(
                application=self,
                group_list_model=self.group_list_model,
                envs_store=self.envs_store,
            )
            self.win.connect("save-env-signal", self.on_save_envs, self.win.show_toast)
            self.win.connect("save-request-signal", self.on_save_requests, self.win.show_toast)
        self.win.present()

    def on_about_action(self, *args):
        """Callback for the app.about action."""
        about = Adw.AboutDialog(
            application_name=const.NAME,
            application_icon="dev.eltonarodrigues.panapidas",
            developer_name="Elton de Andrade Rodrigues",
            version=const.VERSION,
            # Translators: Replace "translator-credits" with your name/username, and optionally an email or URL.
            translator_credits=_("translator-credits"),
            developers=["Elton de Andrade Rodrigues"],
            copyright="© 2026 Elton de Andrade Rodrigues",
            license_type=Gtk.License.GPL_3_0,
            website="https://codeberg.org/eltonarodrigues/panapidas",
        )
        about.present(self.props.active_window)

    def _import_collection(self, _widget: ImportDialog, path: str):
        import_collection = ImportCollection()
        request_group = import_collection.postman_collection(path)
        self.request_group_store.append(request_group)
        self.dataManagement.save_requests(self.request_group_store)
        self.win.show_toast(_("Collection imported successfully!"))

    def on_import_action(self, widget, _):
        import_dialog = ImportDialog()
        import_dialog.connect("import-file-selected", self._import_collection)
        import_dialog.present(self.props.active_window)

    def on_preferences_action(self, widget, _):
        """Callback for the app.preferences action."""
        prefs_dialog = PreferencesPage()
        prefs_dialog.present(self.props.active_window)

    def _apply_delete_request(self, widget: DeleteDialog, response: str, id: str):
        if response != "delete":
            return

        DataManagement.remove_by_id(self.request_group_store, id)
        self.dataManagement.save_requests(self.request_group_store)

    def on_delete(self, action: Gio.SimpleAction, target):
        parent_item_id = target.unpack()

        delete_dialog = DeleteDialog(_("Are you sure you want to delete this item?"))
        delete_dialog.connect(
            "response",
            self._apply_delete_request,
            parent_item_id
        )
        delete_dialog.present(self.win)

    def on_rename(self, action: Gio.SimpleAction, target):
        parent_item_id, new_name = target
        DataManagement.rename_item(
            store=self.request_group_store, id=parent_item_id, new_name=new_name
        )
        self.dataManagement.save_requests(self.request_group_store)

    def on_create(self, action: Gio.SimpleAction, target):
        action_name = action.get_name()
        if action_name == "create-sub-folder":
            parent_item_id = target.unpack()
            DataManagement.add_item(
                item_list=self.request_group_store,
                id=parent_item_id,
                new_item=RequestGroup(name=_("New Group")),
            )

        if action_name == "create-sub-request":
            parent_item_id = target.unpack()
            DataManagement.add_item(
                item_list=self.request_group_store,
                id=parent_item_id,
                new_item=Request(name=_("New Request")),
            )

        if action_name == "create_folder":
            new_group = RequestGroup(name=_("New Group"))
            self.request_group_store.append(new_group)

        if action_name == "create_request":
            new_request = Request(name=_("New Request"))
            self.request_group_store.append(new_request)

        self.dataManagement.save_requests(self.request_group_store)

    def create_action(self, name, callback, target=None, shortcuts=None):
        """Add an application action.

        Args:
            name: the name of the action
            callback: the function to be called when the action is
              activated
            shortcuts: an optional list of accelerators
        """

        action = Gio.SimpleAction.new(name, target)
        action.connect("activate", callback)
        self.add_action(action)
        if shortcuts:
            self.set_accels_for_action(f"app.{name}", shortcuts)



def main(VERSION):
    """The application's entry point."""
    app = PanapidasApplication()
    return app.run(sys.argv)
