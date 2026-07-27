# The Plugin Contract

`Plugin` (`mdf_viewer.plugin_api.plugin.Plugin`) is the base class you implement your plugin against. `PluginContext` is what your plugin *receives*; `Plugin` is what you *write*.

## Metadata

Declare these as plain class attributes on your subclass:

```python
class MyPlugin(Plugin):
    name = "My Plugin"
    version = "1.0"
    description = "One sentence describing what this plugin does."
    author = "Your Name"
```

`name` must be non-empty — the app rejects a subclass that doesn't set it, at class-definition time, not at instantiation. `name` also doubles as the namespace key for `get_setting()`/`set_setting()`, so it must be unique among every plugin the target installation has discovered (a collision with another plugin's name is logged and your plugin is skipped, not silently merged with the other one).

## Lifecycle

- **`activate(self, context)`** — mandatory. Called once, when your plugin is loaded. This is the *only* place you can register a menu action, a dock widget, a tab type, or a preferences page. Store `context` yourself if you need it later (`self._context = context`) — the framework also sets `self.context`, but that's for the framework's own bookkeeping, not guaranteed to be the pattern you want in your own code.
- **`deactivate(self)`** — optional. Called once, when your plugin is unloaded (the app's Plugins → Reload Plugin action, or normal app shutdown). Every event subscription your plugin made (via overriding an `on_*()` method), every menu action/dock widget/tab type/preferences page it registered, and every virtual measurement it registered are **all torn down for you automatically** — you don't need to undo any of that yourself. Override `deactivate()` only for resources *you* created that the framework has no way to know about — the most common case is a background thread: disconnect its result signal so a result arriving after deactivation can't call into a now-torn-down instance. MDF-Viewer's own `plugins/update_checker/` (in the main repo, not this SDK) is a worked example of exactly this pattern — worth reading if your plugin does any background work.

## Event handlers

Seven optional methods, each auto-wired to the matching `PluginContext.subscribe()` call the moment you override it — no manual `subscribe()` call needed:

| Method | Fires when |
|---|---|
| `on_file_loaded(event)` | A measurement file is opened |
| `on_signal_added(event)` | A signal is added to a plot |
| `on_signal_removed(event)` | A signal is removed from a plot |
| `on_selection_changed(event)` | The active signal selection changes |
| `on_cursor_moved(event)` | A visible cursor's position changes |
| `on_measurement_closed(event)` | Any measurement closes — real or virtual, broadcast to every plugin, not targeted |
| `on_measurement_updated(event)` | A virtual measurement's channel tree gains or loses a signal after registration |

Only override the ones you actually use — an un-overridden handler is simply never subscribed, at zero cost.

**A raising handler is caught and logged, never propagated.** If your `on_signal_added` raises, the exception is swallowed (logged on the application side, not surfaced to you) and every *other* subscriber keeps working normally. This means a bug in your event handler degrades silently from your plugin's own perspective — test your handlers directly, don't rely on the app telling you something broke.

**`on_measurement_closed`'s one real caveat:** your plugin's own virtual measurement being closed as part of *your own* plugin's deactivation does **not** reach this handler — by the time your virtual measurements are torn down, your plugin has already been unsubscribed from this event (so it never gets a "your own thing you already know about" callback during its own shutdown). Any *other* still-active plugin, and any close that isn't part of your plugin's own deactivation (a user closing your virtual measurement via File → Close Measurement while your plugin stays active, for instance), does reach this handler normally. See `docs/plugin-context.md`'s virtual measurement section for the full explanation.

**`on_measurement_updated` has no equivalent caveat** — it only ever fires from an explicit `attach_virtual_signal`/`detach_virtual_signal` call your own (still-active) code makes, never as a side effect of your own plugin's deactivation tearing down its virtual measurements.

## Declaring your plugin

Your package's `__init__.py` must end with:

```python
PLUGINS = [MyPlugin]
```

A non-empty list — the application scans your plugin's directory, imports `__init__.py`, and reads this list to know which classes to instantiate and activate. A package can declare more than one `Plugin` subclass here if it bundles several related plugins together (a "toolsuite" package).

## Framework-facing methods (`start`/`stop`)

`Plugin.start(context)`/`Plugin.stop()` exist on the base class, but you never call these yourself — the application calls them, and they call your `activate()`/`deactivate()` in turn, plus framework-internal teardown. Don't override `start`/`stop`; override `activate`/`deactivate` instead.
