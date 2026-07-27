"""Read-only projections and event payloads handed to a plugin.

Every type here is a frozen dataclass — you can read every field but
never mutate one, and you never receive the application's live, mutable
internal objects (in particular, never a PyQtGraph curve/ViewBox handle).
You never construct these yourself; PluginContext builds and hands them
to you.
"""

from typing import Literal

from PyQt6.QtGui import QColor

from mdf_viewer.enums import CursorMode
from mdf_viewer.model.signal_metadata import SignalMetadata

class PluginMeasurementView:
    """Read-only view of one loaded measurement."""

    path: str
    label: str
    offset_s: float
    is_primary: bool
    is_virtual: bool

class PluginSignalView:
    """Read-only view of one active (plotted) signal.

    Deliberately excludes sample data — fetch it separately via
    PluginContext.get_samples(this_view) — and the live curve/view_box
    PyQtGraph handles.
    """

    metadata: SignalMetadata
    color: QColor
    display_mode: str
    marker_shape: str
    line_width: int
    line_style: str
    visible: bool
    measurement: PluginMeasurementView | None

class PluginTabSignals:
    """Active signals of one tab."""

    tab_index: int
    tab_name: str
    is_active: bool
    signals: tuple[PluginSignalView, ...]

class PluginTabCursor:
    """Cursor state of one tab."""

    tab_index: int
    tab_name: str
    is_active: bool
    mode: CursorMode
    positions: tuple[float, ...]

# ---------------------------------------------------------------------------
# Event payloads delivered via PluginContext.subscribe() / a Plugin's
# auto-wired on_*() handler methods. `tab_index` is None if the tab has
# since been closed by the time your handler runs — always check for that
# before indexing into anything by it.
# ---------------------------------------------------------------------------

class PluginFileLoadedEvent:
    path: str
    tab_index: int | None

class PluginSignalAddedEvent:
    signal: PluginSignalView
    tab_index: int | None

class PluginSignalRemovedEvent:
    signal: PluginSignalView
    tab_index: int | None

class PluginSelectionChangedEvent:
    selected: tuple[PluginSignalView, ...]
    tab_index: int | None

class PluginCursorMovedEvent:
    positions: tuple[float, ...]
    mode: CursorMode
    tab_index: int | None

class PluginMeasurementClosedEvent:
    """Fires for ANY measurement close, real or virtual — broadcast, not
    targeted at whichever plugin (if any) owns the measurement. Check
    `is_virtual` (and your own bookkeeping, e.g. a label you recognize) to
    tell whether this was your own measurement. Note: a plugin's own
    virtual measurement being closed as part of that SAME plugin's own
    deactivation does NOT reach this handler — only still-active plugins
    (including this same plugin observing some OTHER measurement's close)
    receive it. See the SDK's plugin-context.md for the full explanation.
    """

    label: str
    is_virtual: bool

class PluginMeasurementUpdatedEvent:
    """Fires when a virtual measurement's channel tree gains or loses a
    signal after registration. Carries the affected signal's name as a
    plain string, not a PluginSignalView — the signal may never have
    been plotted, so there's no live signal to build a view from.
    """

    label: str
    is_virtual: bool
    signal_name: str
    change: Literal["attached", "detached"]
