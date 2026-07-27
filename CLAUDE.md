# MDF-Viewer Plugin SDK — Context for Claude Code

## What this repo is

This is the **plugin-author SDK** for [MDF-Viewer](https://github.com/andalf-74/MDF-Viewer), a desktop viewer for ASAM MDF measurement data files. It contains:

- `stubs/` — type stubs (`.pyi`) only, for editor autocomplete and static type-checking. No runtime implementation lives here.
- `docs/` — the plugin contract, the `PluginContext` reference, and the dev workflow.
- `examples/signal_statistics/` — a real, working reference plugin, copied from MDF-Viewer's own repo.

**This repo is not something you `pip install` or run.** A plugin only ever runs inside a real MDF-Viewer installation — `Plugin.activate(context)` needs a live `PluginContext` wired to a running application, which doesn't exist outside it. This repo exists purely to help you *write* a plugin with good editor support, and to document what's available to it.

## Before writing any plugin code: interview the user

**Do not generate a plugin from an under-specified description.** If someone opens this repo with Claude Code and says something like "write me a plugin that does X," ask focused questions first — one at a time, waiting for each answer, the same way you'd scope any non-trivial feature. Don't proceed to code until you have real answers, not assumptions.

Questions worth asking, roughly in this order (skip any the user has already answered unprompted):

1. **What category does this fall into?** Analysis (computes something from existing signals), visualization (a new way to look at data — a custom tab type, a dock widget), export (gets data out to some external format/destination), processing (transforms signals, possibly creating new virtual ones), import (brings in data from a non-MDF source, likely via a virtual measurement), or file manipulation (works with files on disk somehow). This shapes almost everything downstream.
2. **What's the trigger?** A menu action the user clicks on demand, a docked widget that's always visible and reactive, a dialog that opens on demand, a whole new tab type, or purely automatic (runs on some event with no direct user trigger at all)?
3. **What does it need to read from the running application?** Active signals (and if so, from all tabs or just the current one?), sample data (raw timestamps/values), loaded measurements, cursor positions — or nothing at all beyond what the user directly provides it?
4. **Does it need to react to events as they happen**, or only act when explicitly triggered? If reactive: which of `on_file_loaded`/`on_signal_added`/`on_signal_removed`/`on_selection_changed`/`on_cursor_moved`/`on_measurement_closed`/`on_measurement_updated` actually apply — don't default to subscribing to everything "just in case."
5. **Does it need to persist anything** between application restarts (a setting, a configuration, a last-used value)? If yes, it'll want a preferences page and `get_setting`/`set_setting`.
6. **Does it create new signals or measurements**, rather than just reading existing ones? If yes, that's the virtual measurement API (`create_virtual_signal`/`create_virtual_measurement`/`attach_virtual_signal`/`detach_virtual_signal`/`register_virtual_measurement`) — read `docs/plugin-context.md`'s virtual measurements section together before writing that part; it has a real subtlety around `on_measurement_closed` worth understanding up front, not discovering later. If it needs to keep growing the same measurement over time (adding/replacing signals across several separate triggers, not just once at creation), see that section's "Growing a measurement over time" example.
7. **Does it do anything slow or blocking** — a network call, a long computation, reading a large external file? If yes, it needs a background thread, and you should read MDF-Viewer's own `plugins/update_checker/` (in the main repo, not this one) as a worked example of the teardown pattern that avoids a real crash class this project has already hit once (an in-flight thread with no cleanup path, crashing on Reload or app shutdown).

You don't need to ask every question in a fixed order as a rigid checklist — if the user's initial description already answers several of these, skip straight past them. The goal is arriving at a clear, concrete plan before code, not performing a scripted interview.

## After the interview: point at the real reference

Once you know the shape of the plugin, read the relevant section(s) of `docs/plugin-contract.md` and `docs/plugin-context.md` together with the user before writing code — don't rely on this file's own summaries above as a substitute for the actual method-by-method behavior notes there (return types, what happens on failure, lifecycle restrictions). `examples/signal_statistics/` is a complete, real, working plugin (menu-free, a docked widget, one event subscription) worth reading end to end as a template for overall shape, even if the new plugin's actual logic is unrelated.

## What this SDK does not cover

- **Anything about MDF-Viewer's own internals** beyond the `plugin_api` surface — don't read or reference MDF-Viewer's own source unless the user has a local checkout and explicitly wants to look something up in it. A plugin only ever imports `mdf_viewer.plugin_api.*` (plus whatever real third-party libraries it needs, e.g. `PyQt6`, `numpy`) — never anything under `mdf_viewer.view`/`mdf_viewer.controller`/etc., even though those happen to be importable from inside a real installation. That boundary is deliberate and enforced by convention, not by Python's import system.
- **Packaging/distributing a finished plugin** to other users. This SDK covers writing and testing a plugin against a local installation; it says nothing about how a finished plugin gets shared, versioned, or installed by someone else.

## Keeping this SDK in sync

The stubs here are hand-maintained against MDF-Viewer's real `plugin_api` package, updated as a manual step in that repo's own release checklist (`docs/release.md`) whenever the public surface changes — not generated by CI or kept in sync via `git subtree`. If something in `stubs/` looks stale or wrong compared to a real installation's actual behavior, that's a bug in this SDK, not in your plugin — flag it (open an issue against this SDK repo, or against `andalf-74/MDF-Viewer` if you're not sure which), don't silently work around it.
