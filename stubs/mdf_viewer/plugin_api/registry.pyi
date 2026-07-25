"""Types describing what a plugin has registered.

You never construct these directly or touch PluginRegistry yourself —
PluginContext's register_*() methods build these for you. Included here
because PluginContext's own return-type annotations don't need them, but
knowing the shape helps when reading MDF-Viewer's own source for
reference (e.g. if you're debugging why a registration didn't show up).
"""

from typing import Callable, Literal

from PyQt6.QtWidgets import QWidget

DockWidgetMode = Literal["docked", "dialog"]

class MenuActionRegistration:
    plugin_name: str
    label: str
    callback: Callable[[], None]

class DockWidgetRegistration:
    plugin_name: str
    title: str
    widget_factory: Callable[[], QWidget]
    mode: DockWidgetMode

class TabTypeRegistration:
    """A plugin-registered tab type — a template a user can create any
    number of independent tab instances from, unlike a dock widget's
    single cached instance."""

    plugin_name: str
    type_id: str
    display_name: str
    view_factory: Callable[[], QWidget]

class PreferencesPageRegistration:
    """A plugin-registered preferences page — at most one per plugin,
    shown as one tab in the shared "Plugin Preferences…" dialog."""

    plugin_name: str
    title: str
    widget_factory: Callable[[], QWidget]

class PluginRegistry:
    menu_actions: list[MenuActionRegistration]
    dock_widgets: list[DockWidgetRegistration]
    tab_types: list[TabTypeRegistration]
    preferences_pages: list[PreferencesPageRegistration]
