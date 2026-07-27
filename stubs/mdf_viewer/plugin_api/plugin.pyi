"""Plugin — the base class you implement your plugin against.

PluginContext (plugin_api/context.pyi) is what your plugin RECEIVES;
Plugin is what you WRITE. Declare metadata as class attributes, override
activate() (mandatory), deactivate() (optional), and any of the seven
on_*() event handlers you need (optional — only override the ones you
use; each is auto-wired to the matching PluginContext.subscribe() call
for you, with no manual subscribe() needed).
"""

from typing import Any

from mdf_viewer.plugin_api.context import PluginContext
from mdf_viewer.plugin_api.types import (
    PluginCursorMovedEvent,
    PluginFileLoadedEvent,
    PluginMeasurementClosedEvent,
    PluginMeasurementUpdatedEvent,
    PluginSelectionChangedEvent,
    PluginSignalAddedEvent,
    PluginSignalRemovedEvent,
)

class Plugin:
    # ------------------------------------------------------------------
    # Class-attribute metadata — set these on your subclass. `name` must
    # be non-empty (enforced at class-definition time, not __init__) and
    # must be globally unique among every plugin the app discovers — it
    # is also the namespace key for get_setting()/set_setting().
    # ------------------------------------------------------------------

    name: str
    version: str
    description: str
    author: str

    # Set by the framework once your plugin is active — read-only from
    # your own code, useful if you stashed context yourself in
    # activate() too and want a second way to reach it.
    context: PluginContext | None

    def activate(self, context: PluginContext) -> None:
        """Called once, when your plugin is loaded. Mandatory — this is
        the only place you can register a menu action, a dock widget, a
        tab type, a preferences page, or (implicitly, via overriding an
        on_*() method) an event subscription. Store *context* yourself
        (e.g. self._context = context) if you need it later outside an
        event handler.
        """
        ...

    def deactivate(self) -> None:
        """Called once, when your plugin is unloaded (Reload, or app
        shutdown). Optional — override if you have your own resources
        to clean up beyond what the framework already handles for you
        automatically (event subscriptions, registered UI, and virtual
        measurements are all torn down for you with no code needed).
        A common reason to override this: disconnecting a background
        QThread's signal so a result arriving after deactivation can't
        reach a torn-down instance — see MDF-Viewer's own
        plugins/update_checker/ for a worked example of this exact
        pattern.
        """
        ...

    def on_file_loaded(self, event: PluginFileLoadedEvent) -> None:
        """Override to be notified whenever a measurement file is opened."""
        ...

    def on_signal_added(self, event: PluginSignalAddedEvent) -> None:
        """Override to be notified whenever a signal is added to a plot."""
        ...

    def on_signal_removed(self, event: PluginSignalRemovedEvent) -> None:
        """Override to be notified whenever a signal is removed from a plot."""
        ...

    def on_selection_changed(self, event: PluginSelectionChangedEvent) -> None:
        """Override to be notified whenever the active signal selection changes."""
        ...

    def on_cursor_moved(self, event: PluginCursorMovedEvent) -> None:
        """Override to be notified whenever a visible cursor's position changes."""
        ...

    def on_measurement_closed(self, event: PluginMeasurementClosedEvent) -> None:
        """Override to be notified whenever ANY measurement closes, real
        or virtual — broadcast, not targeted at whichever plugin (if
        any) owns it. See PluginMeasurementClosedEvent's own docstring
        for an important caveat: your own virtual measurement being
        closed as part of your OWN plugin's deactivation does NOT reach
        this handler.
        """
        ...

    def on_measurement_updated(self, event: PluginMeasurementUpdatedEvent) -> None:
        """Override to be notified whenever a virtual measurement's
        channel tree gains or loses a signal after registration
        (event.signal_name, event.change is "attached" or "detached").
        Broadcast, not targeted — the same as on_measurement_closed.
        Unlike on_measurement_closed, there's no plugin-deactivation-
        teardown ordering subtlety here: this only ever fires from an
        explicit attach_virtual_signal/detach_virtual_signal call your
        own (still-active) code makes.
        """
        ...

    @property
    def is_active(self) -> bool: ...

    # ------------------------------------------------------------------
    # Framework-facing lifecycle — the real MDF-Viewer app calls these;
    # you never call them yourself.
    # ------------------------------------------------------------------

    def start(self, context: PluginContext) -> bool: ...
    def stop(self) -> None: ...
