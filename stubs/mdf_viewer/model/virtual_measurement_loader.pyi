from mdf_viewer.model.virtual_signal import VirtualSignal

class VirtualMeasurementLoader:
    """A measurement with no real file behind it — its data is entirely
    plugin-supplied.

    Never construct this directly — use PluginContext.create_virtual_measurement().
    Attach signals to it via PluginContext.attach_virtual_signal(), then
    call PluginContext.register_virtual_measurement() to make it visible
    in the app. Attaching (and detaching) also works after registering —
    a measurement can keep growing or shrinking for the whole session,
    not just at construction.
    """

    def attach(self, signal: VirtualSignal) -> None: ...
    def detach(self, signal: VirtualSignal) -> int | None: ...
