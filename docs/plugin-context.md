# PluginContext Reference

`PluginContext` is the only object a plugin is ever handed by the application, and the only application object your code should ever touch — never reach into `mdf_viewer.view`, `mdf_viewer.controller`, or any other internal module directly, even if you can technically import it. Everything you need is exposed here, deliberately, as a stable contract; internal modules are not, and change without notice.

One instance is constructed per plugin, at load time, and passed to your `activate(context)`.

## Read access

`active_signals`, `measurements`, and `cursor_positions` are **properties**, not cached snapshots — each access recomputes from the application's current live state and returns a fresh, read-only, frozen projection. You never receive the application's actual internal signal/measurement/tab objects, and in particular never a PyQtGraph `curve`/`view_box` handle — those stay entirely inside the application, by design, so a plugin can never corrupt live rendering state or desync the app's internal bookkeeping.

- **`active_signals: list[PluginTabSignals]`** — every tab's active (plotted) signals, in tab order. Each `PluginTabSignals` tells you the tab's index, name, whether it's the currently active tab, and its signals as `PluginSignalView`s.
- **`measurements: list[PluginMeasurementView]`** — every loaded measurement (real or virtual), with which one is Primary.
- **`cursor_positions: list[PluginTabCursor]`** — every tab's current cursor mode + positions.
- **`get_samples(signal_view) -> tuple[np.ndarray, np.ndarray] | None`** — timestamps/values for a `PluginSignalView` you already hold. Returns `None` if that signal has since been removed from the plot (the view you're holding is a snapshot from whenever you obtained it — the underlying signal may no longer exist by the time you call this). Always returns **copies**, never the application's live arrays — mutating the returned arrays has no effect on the app. Not itself live/reactive: call it again whenever you need current data, don't assume a single call result stays valid.

## Application window / version access

- **`main_window: QMainWindow | None`** — the application's real main window. Unlike every other accessor here, this is the **live object itself**, not a read-only projection — use it to parent a modal dialog your plugin constructs (`QMessageBox(context.main_window)`, etc.). `None` only in a test/headless context with no window constructed.

  **One real footgun:** `activate()` runs *before* the main window is shown. A plugin that calls `.exec()` on a modal dialog synchronously from inside `activate()` itself blocks the entire application from finishing startup until that dialog is dismissed. Only show dialogs from a later callback — a menu action's handler, an event handler, a background thread's completion — never directly inside `activate()`.

- **`app_version: str`** — the running application's own version string (e.g. `"2.2"`). Exists so a plugin that needs to compare against the running version (an update checker, a compatibility check) doesn't need to import `mdf_viewer.__version__` directly, which would reach outside this documented boundary.

## Per-plugin settings

A namespaced key/value store, persisted across application restarts, backed by the application's own settings file.

- **`get_setting(key, default=None) -> Any`** — read one of your plugin's own settings. Returns `default`, without ever writing it back, if the key was never set. Usable at any point after your plugin has a context — including from inside `activate()` itself, or from inside a preferences page's `widget_factory` — no narrower lifecycle restriction.
- **`set_setting(key, value) -> None`** — persist one of your plugin's own settings. `value` must be JSON-serializable: `str`/`int`/`float`/`bool`/`None`, or a `list`/`dict` composed of the same, with `str` keys at *every* nesting level of any nested dict. A value that fails this is rejected and logged, not raised — check your plugin's logs if a setting isn't sticking.

Namespacing is automatic and keyed by your plugin's `name` — you never see or manage the namespace yourself, just call `get_setting`/`set_setting` with your own plain key names.

## UI registration

All four registration methods are only meaningful when called from inside `activate()` — nothing renders until your plugin is fully activated, and calling them later has no defined effect.

- **`register_menu_action(label, callback)`** — adds one entry to the application's single "Plugins" menu. No placement control: every plugin's actions land in the same menu, in registration order, alongside a Rescan/Reload section and (if any plugin has one) a "Plugin Preferences…" entry.
- **`register_dock_widget(title, widget_factory, mode)`** — `mode="docked"` adds a titled pane alongside the app's own Info/Properties panels, always visible once your plugin is active. `mode="dialog"` instead adds a `"<title>…"` entry to the Plugins menu that opens your widget as a modal dialog on demand. Either way, `widget_factory` is called **once, lazily** — only when the widget/dialog is actually first needed — and the returned widget is cached and reused from then on, not rebuilt on every open.
- **`register_tab_type(type_id, display_name, view_factory)`** — registers a tab *type*, a template a user can create any number of independent instances of via the app's "New Tab" menu — unlike `register_dock_widget`'s single cached instance, `view_factory` is called **fresh every time** a new tab of this type is created. `type_id` must be globally unique: not `"plot"` (reserved for the app's own built-in tab type) and not already claimed by another plugin — a collision is logged and your registration is silently dropped, not raised, so check your logs if a tab type you registered doesn't show up.
- **`register_preferences_page(title, widget_factory)`** — registers your plugin's own tab in the shared "Plugin Preferences…" dialog. At most one per plugin — a second call from the same plugin is logged and dropped; the first registration wins. `widget_factory` is called once, lazily, cached and reused across every later opening of the dialog. **Your widget is responsible for persisting its own changes as the user edits it**, via `get_setting`/`set_setting` calls wired to your widget's own signals (a checkbox's `toggled`, a line edit's `textChanged`, etc.) — the dialog itself provides only a Close button, no separate Apply/OK step and no way to discard an in-progress edit.

## Virtual measurements

A **virtual measurement** is an entry in the application's measurement pool that behaves like any file-backed measurement to the rest of the app — Signal Browser, plotting, offset/Primary/Sync — without being backed by a real file on disk. A **virtual signal** is the individual channel-level building block a virtual measurement is made of. Two real use cases this exists for: computed/artificial signals, and custom file-format support (a plugin that reads some foreign format and exposes it as a virtual measurement, without the core app ever needing to know that format exists).

Workflow, in order:

```python
def activate(self, context):
    self._context = context
    context.register_menu_action("Create My Measurement", self._on_create)

def _on_create(self):
    context = self._context

    def resolver():
        # Called by the app only when this signal is actually needed for
        # display — never eagerly, possibly more than once. Must be cheap
        # and return fresh data each call.
        timestamps = ...  # np.ndarray
        samples = ...     # np.ndarray
        return SignalData(timestamps=timestamps, samples=samples), SignalMetadata(name="My Signal", unit="V")

    signal = context.create_virtual_signal("My Signal", resolver, unit="V")
    measurement = context.create_virtual_measurement()
    context.attach_virtual_signal(measurement, signal)
    context.register_virtual_measurement(measurement, "My Measurement")
```

- **`create_virtual_signal(name, resolver, *, unit="", comment="") -> VirtualSignal`** — `resolver` is a zero-argument callable returning `(SignalData, SignalMetadata)`. It's invoked lazily, only when the application actually needs this signal's data (e.g. when the user clicks to plot it) — never at creation time.
- **`create_virtual_measurement() -> VirtualMeasurementLoader`** — an empty measurement, not yet visible anywhere.
- **`attach_virtual_signal(measurement, signal)`** — attaches a signal to a measurement's channel tree. Works at any point in the measurement's lifetime, not only before registering — if the measurement is already registered, the Signal Browser reflects the new signal immediately.
- **`detach_virtual_signal(measurement, signal)`** — detaches a signal, found by identity, from a measurement's channel tree. If that signal is currently plotted anywhere, it's removed from every plot immediately. A no-op if the signal was never attached to that measurement.
- **`register_virtual_measurement(measurement, label)`** — adds the measurement to the application's pool: it now appears in the Signal Browser with a `"(virtual)"` badge, its Replace… action is disabled (there's no file to replace), and it otherwise behaves like a real measurement for offset/Primary/Sync purposes. `label` is auto-disambiguated against existing labels if it collides (`"My Measurement"` → `"My Measurement (2)"`) — you don't need to track uniqueness yourself. Calling this again with the *same* measurement instance that's already registered is a safe, logged no-op — you don't need to track registration state yourself either.

**Teardown is automatic:** every virtual measurement your plugin has registered is removed from the pool the moment your plugin deactivates (Reload, or app shutdown) — you never need to close these yourself.

### Growing a measurement over time

`attach_virtual_signal`/`detach_virtual_signal` aren't limited to the initial create-and-register step above — a measurement can keep growing (or shrinking) for the whole session, from any later callback. This is the shape a "Signal Calculator"-style plugin wants: create and register the measurement once, then add (or replace) one computed signal at a time as the user keeps working, without ever creating a second measurement:

```python
def activate(self, context):
    self._context = context
    self._measurement = None
    context.register_menu_action("Create Result Measurement", self._on_create)
    context.register_menu_action("Add Another Result", self._on_add_result)

def _on_create(self):
    self._measurement = self._context.create_virtual_measurement()
    self._context.register_virtual_measurement(self._measurement, "Results")

def _on_add_result(self):
    # Called again and again, e.g. each time the user submits a new
    # formula — no new measurement is created, the same one just grows.
    if self._measurement is None:
        return
    signal = self._context.create_virtual_signal("Result", self._resolver_for_latest_formula())
    self._context.attach_virtual_signal(self._measurement, signal)
```

Each `attach_virtual_signal` call here shows up in the Signal Browser immediately, with no need to re-register anything.

**The one real subtlety, worth understanding before you rely on `on_measurement_closed`:** when your plugin deactivates, it's unsubscribed from `measurement_closed` *before* its virtual measurements are torn down — deliberately, so it never gets a redundant "your own thing you already know about" callback during its own shutdown. This means:

- If a **user** closes your virtual measurement via File → Close Measurement while your plugin stays active the whole time, your `on_measurement_closed` fires normally — this path works exactly as you'd expect.
- If **your plugin itself** is deactivated (Reload, or app shutdown) and that's what removes your virtual measurement, your `on_measurement_closed` does **not** fire for that removal — there's no code running in your plugin instance to receive it by the time it happens. Only some *other*, still-active plugin's `on_measurement_closed` would see it.

If you need to confirm a virtual measurement was actually removed as part of your own deactivation, don't rely on the event — check the state directly (e.g. via your own `deactivate()` override, or by simply trusting the guarantee: it's always removed, unconditionally, regardless of whether any event fires for it).

## Event subscription (advanced)

`subscribe(event_name, handler)` / `unsubscribe_all()` exist for the rare case where you need to subscribe or unsubscribe dynamically at runtime, rather than for your plugin's entire lifetime. For the normal case — "run this whenever X happens, for as long as my plugin is active" — override the matching `on_*()` method on your `Plugin` subclass instead (see `plugin-contract.md`); it's auto-wired for you with no `subscribe()` call needed, and automatically unsubscribed on deactivation.

`event_name` must be one of: `"file_loaded"`, `"signal_added"`, `"signal_removed"`, `"selection_changed"`, `"cursor_moved"`, `"measurement_closed"`, `"measurement_updated"`.
