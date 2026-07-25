from typing import Callable

from mdf_viewer.model.signal_data import SignalData
from mdf_viewer.model.signal_metadata import SignalMetadata

class VirtualSignal:
    """One plugin-contributed signal, not yet attached to any measurement.

    Never construct this directly — use PluginContext.create_virtual_signal(),
    which builds the `template` for you from the name/unit/comment you pass
    it. `resolver` is called by the application only when the signal is
    actually needed for display, never eagerly — it must be cheap to call
    repeatedly and return fresh data each time (no caching assumed).
    """

    name: str
    resolver: Callable[[], tuple[SignalData, SignalMetadata]]
    template: SignalMetadata
