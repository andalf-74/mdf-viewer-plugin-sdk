"""PluginContext — the only object your plugin ever receives from the
application, and the only application object it should ever touch.

One instance is constructed per plugin, passed to your activate(context).
Every read accessor returns a read-only, frozen projection — you never
get the application's live, mutable internal signal/measurement/tab
objects. See docs/plugin-context.md in this SDK for full behavior notes
on each method (get_samples() returning None post-removal, the two
dock-widget modes, activate()-time restrictions, etc.) — this stub only
carries signatures and short summaries.
"""

from typing import Any, Callable

from PyQt6.QtWidgets import QMainWindow, QWidget

from mdf_viewer.model.signal_data import SignalData
from mdf_viewer.model.signal_metadata import SignalMetadata
from mdf_viewer.model.virtual_measurement_loader import VirtualMeasurementLoader
from mdf_viewer.model.virtual_signal import VirtualSignal
from mdf_viewer.plugin_api.registry import DockWidgetMode
from mdf_viewer.plugin_api.types import (
    PluginMeasurementView,
    PluginTabCursor,
    PluginTabSignals,
)

class PluginContext:
    # ------------------------------------------------------------------
    # Read access — current application state, recomputed fresh on
    # every access (not cached snapshots).
    # ------------------------------------------------------------------

    @property
    def active_signals(self) -> list[PluginTabSignals]:
        """Every tab's active (plotted) signals, in tab order."""
        ...

    @property
    def measurements(self) -> list[PluginMeasurementView]:
        """Every loaded measurement (real or virtual), with which one is Primary."""
        ...

    @property
    def cursor_positions(self) -> list[PluginTabCursor]:
        """Current cursor state (mode + positions) of every tab."""
        ...

    def get_samples(self, signal_view: Any) -> tuple[Any, Any] | None:
        """Timestamps/values (as numpy arrays) for a PluginSignalView you
        already hold, or None if that signal has since been removed from
        the plot. Always returns copies — never the application's live
        arrays. Call this again for fresh data; it is not itself live/
        reactive.
        """
        ...

    # ------------------------------------------------------------------
    # Application window/version access
    # ------------------------------------------------------------------

    @property
    def main_window(self) -> QMainWindow | None:
        """The application's real main window, to parent a modal dialog
        your plugin constructs itself. Unlike every other accessor here,
        this is the live object itself, not a read-only projection. None
        only in a test/headless context. Do not call .exec() on a dialog
        parented to this synchronously from inside activate() itself —
        activate() runs before the window is shown, and doing so would
        block application startup.
        """
        ...

    @property
    def app_version(self) -> str:
        """The running application's own version string, e.g. "2.2"."""
        ...

    # ------------------------------------------------------------------
    # Per-plugin settings — a namespaced key/value store, persisted
    # across restarts, backed by the application's own settings file.
    # ------------------------------------------------------------------

    def get_setting(self, key: str, default: Any = ...) -> Any:
        """Read one of your plugin's own persisted settings. Returns
        *default*, without persisting it, if the key was never set.
        Usable at any point after your plugin has a context, including
        from inside activate() itself or a preferences page's
        widget_factory.
        """
        ...

    def set_setting(self, key: str, value: Any) -> None:
        """Persist one of your plugin's own settings. *value* must be
        JSON-serializable (str/int/float/bool/None/list/dict of the
        same, with only str dict keys at every nesting level) — anything
        else is rejected and logged, not raised.
        """
        ...

    # ------------------------------------------------------------------
    # UI registration — all four are only meaningful when called from
    # inside activate(); nothing renders until your plugin is fully
    # activated.
    # ------------------------------------------------------------------

    def register_menu_action(self, label: str, callback: Callable[[], None]) -> None:
        """Add one entry to the application's single "Plugins" menu.
        No placement control — every plugin's actions land in the same
        menu, in registration order.
        """
        ...

    def register_dock_widget(
        self, title: str, widget_factory: Callable[[], QWidget], mode: DockWidgetMode,
    ) -> None:
        """Register a dock widget. mode="docked" adds it as a titled
        pane alongside the app's own Info/Properties panels; mode="dialog"
        adds a "<title>…" entry to the Plugins menu that opens it as a
        modal dialog on demand. widget_factory is called once, lazily,
        the first time the widget/dialog is actually needed — the
        returned widget is then cached and reused.
        """
        ...

    def register_tab_type(
        self, type_id: str, display_name: str, view_factory: Callable[[], QWidget],
    ) -> None:
        """Register a tab type — a template a user can create any number
        of independent instances of via the app's "New Tab" menu, unlike
        register_dock_widget's single cached instance. view_factory is
        called fresh every time a new tab of this type is created.
        type_id must be globally unique (not "plot", and not already
        used by another plugin) — a collision is logged and the
        registration dropped, not raised.
        """
        ...

    def register_preferences_page(
        self, title: str, widget_factory: Callable[[], QWidget],
    ) -> None:
        """Register your plugin's own tab in the shared "Plugin
        Preferences…" dialog — at most one per plugin; a second call is
        logged and dropped. widget_factory is called once, lazily, and
        the returned widget is cached and reused across every later
        opening of the dialog. Your widget is responsible for persisting
        its own changes as the user edits it (via get_setting/
        set_setting) — the dialog itself has no Apply/OK step, only
        Close.
        """
        ...

    # ------------------------------------------------------------------
    # Virtual measurement contribution — a measurement that behaves like
    # any file-backed one to the rest of the app (Signal Browser,
    # plotting, offset/Primary/Sync) without being backed by a real
    # file. See docs/plugin-context.md for the full workflow.
    # ------------------------------------------------------------------

    def create_virtual_signal(
        self,
        name: str,
        resolver: Callable[[], tuple[SignalData, SignalMetadata]],
        *,
        unit: str = ...,
        comment: str = ...,
    ) -> VirtualSignal:
        """Create a virtual signal, not yet attached to any measurement.
        *resolver* is called by the application only when the signal is
        actually needed for display — never eagerly here, and possibly
        more than once, so it must be cheap and return fresh data each
        call rather than assuming it's called exactly once.
        """
        ...

    def create_virtual_measurement(self) -> VirtualMeasurementLoader:
        """Create an empty virtual measurement. Not yet visible anywhere
        — attach signals via attach_virtual_signal(), then call
        register_virtual_measurement() to add it to the pool.
        """
        ...

    def attach_virtual_signal(
        self, measurement: VirtualMeasurementLoader, signal: VirtualSignal,
    ) -> None:
        """Attach *signal* to *measurement*'s channel tree. Callable at
        any point in *measurement*'s lifetime — not only before
        register_virtual_measurement(). If *measurement* is already
        registered, the Signal Browser reflects the new signal
        immediately.
        """
        ...

    def detach_virtual_signal(
        self, measurement: VirtualMeasurementLoader, signal: VirtualSignal,
    ) -> None:
        """Detach *signal* from *measurement*'s channel tree, by
        identity. If *signal* is currently plotted anywhere, it is
        removed from every plot immediately. A no-op if *signal* was
        never attached to *measurement*.
        """
        ...

    def register_virtual_measurement(self, measurement: VirtualMeasurementLoader, label: str) -> None:
        """Add *measurement* to the application's measurement pool —
        makes it visible in the Signal Browser (with a "(virtual)"
        badge) and everywhere else a real measurement would be. *label*
        is auto-disambiguated against existing labels if it collides
        (e.g. "My Measurement" -> "My Measurement (2)") — you don't need
        to track uniqueness yourself. Calling this again with the same
        *measurement* instance that's already registered is a safe,
        logged no-op — you don't need to track whether you've already
        registered it. Every virtual measurement your plugin has
        registered is automatically removed when your plugin deactivates
        (Reload, or app shutdown) — you don't need to clean these up
        yourself either.
        """
        ...

    # ------------------------------------------------------------------
    # Event subscription — normally you don't call subscribe() directly;
    # override the matching on_*() method on your Plugin subclass
    # instead, and it's auto-wired for you. subscribe() exists for the
    # rare case you need to subscribe/unsubscribe dynamically at runtime
    # rather than for your plugin's whole lifetime.
    # ------------------------------------------------------------------

    def subscribe(self, event_name: str, handler: Callable[[Any], None]) -> None:
        """Subscribe *handler* to one of: "file_loaded", "signal_added",
        "signal_removed", "selection_changed", "cursor_moved",
        "measurement_closed", "measurement_updated". A raising handler
        is caught and logged, never propagated — it won't break the
        event bus for other subscribers, but your plugin also won't be
        told it failed.
        """
        ...

    def unsubscribe_all(self) -> None:
        """Disconnect every handler this context has ever subscribed.
        You normally never need to call this yourself — it's called
        automatically when your plugin deactivates.
        """
        ...
