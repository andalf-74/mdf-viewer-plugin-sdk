# Developing a Plugin

## There is no sandbox — your plugin's dev folder *is* a real install's plugins directory

A plugin never runs standalone. `Plugin.activate(context)` needs a real `PluginContext` wired to a real, running `AppController` — that only exists inside the actual MDF-Viewer application. There's no way to unit-test a plugin's `activate()` logic outside the real app (though you can, and should, unit-test any pure logic your plugin contains — parsing, computation, anything that doesn't touch `PluginContext` — with ordinary `pytest`).

This means your plugin's development folder should be, directly, the `plugins/<your-plugin-name>/` directory of a real MDF-Viewer installation on your machine:

- **Running from an editable source checkout** (if you have one): `<repo>/plugins/<your-plugin-name>/`.
- **Running a packaged install** (installer or portable build): the `plugins/` folder next to `MDF-Viewer.exe` — create it if it doesn't already exist, or check Preferences for a configured override path.

Your plugin package needs, at minimum:

```
plugins/my_plugin/
    __init__.py    # imports Plugin, defines your subclass, ends with PLUGINS = [MyPlugin]
```

A multi-file package works too (`__init__.py` importing from sibling modules in the same folder) — nothing about the loading mechanism requires a single file.

## The stubs in this SDK are for your editor, not for running anything

Everything under `stubs/` in this SDK is type stubs only (`.pyi` files) — signatures and docstrings, no real implementation. Point your editor/type-checker's stub search path (or your `pyproject.toml`'s `[tool.mypy] mypy_path`, or your editor's equivalent setting) at this SDK's `stubs/` directory to get autocomplete and type-checking for `mdf_viewer.plugin_api.*` while you write your plugin. Don't try to `pip install` this SDK or import from it at runtime — there's nothing real behind these stubs to import; the real `mdf_viewer` package only exists inside an actual MDF-Viewer installation, and that's what actually runs your code.

## The test/iterate loop

1. Write/edit your plugin's `__init__.py` (and any sibling modules) directly in the real installation's `plugins/<name>/` folder.
2. Launch the real MDF-Viewer application.
3. See your plugin's menu action / dock widget / tab type / preferences page in the running app; exercise it.
4. Make a change, and reload it without restarting the whole application:
   - **Plugins → Rescan Plugins** — discovers a plugin folder that wasn't active yet (a brand new plugin, or one that failed to load and you've now fixed).
   - **Plugins → Reload Plugin → \<your plugin's name\>** — re-imports your plugin's code from disk and reactivates it, for a plugin that's already active. This is what you'll use for almost every edit-test cycle once your plugin is up and running.

Reload calls your plugin's `deactivate()` (tearing down everything it registered/subscribed, and every virtual measurement it owns), purges Python's cached bytecode for your plugin's module(s) so a rapid edit-reload cycle can't silently re-serve stale code, re-imports fresh from disk, and calls `activate()` again on a brand-new instance. If your fresh code fails to activate, the plugin is left unloaded — not rolled back to the previous working copy — so check the application's log output if a Reload doesn't show what you expect.

## What to check before considering a change done

- **Menu actions / dock widgets / tab types / preferences pages** — actually click/open them in the running app. A registration that never renders (a typo'd `type_id` collision, an exception inside your `widget_factory`) is usually only visible as something silently *not appearing*, logged but not surfaced as an error dialog — check the console/log output, not just "did anything crash."
- **Anything touching a background thread** — if your plugin does any async work (a network call, a long computation), test the Reload-mid-operation case specifically: start the operation, then Reload your plugin before it finishes. This is exactly the scenario that caught a real crash during MDF-Viewer's own `plugins/update_checker/` development (see its `deactivate()` for the fix) — an in-flight background thread with no teardown path can crash the whole application, not just your plugin, when the app or your plugin shuts down mid-operation.
- **Virtual measurements, if you use them** — confirm the `"(virtual)"` badge and disabled Replace… action render correctly, and that Reloading your plugin actually removes your measurement from the Signal Browser (this happens automatically — see `plugin-context.md`'s virtual measurements section for what to expect from `on_measurement_closed` around this, since it's easy to misread as a bug when it doesn't fire the way you might guess).
