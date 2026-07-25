# MDF-Viewer Plugin SDK

Everything a third-party developer needs to write a plugin for [MDF-Viewer](https://github.com/andalf-74/MDF-Viewer), a free, open-source viewer for ASAM MDF (MDF3/MDF4) measurement data files.

**This is stubs and documentation, not a runnable package.** A plugin only ever runs inside a real MDF-Viewer installation — there is no standalone SDK runtime, and nothing here is meant to be `pip install`ed.

## What's here

```
stubs/          Type stubs (.pyi) for mdf_viewer.plugin_api — editor autocomplete
                and static type-checking only, no real implementation.
docs/
  plugin-contract.md    The Plugin base class: metadata, lifecycle, event handlers.
  plugin-context.md     PluginContext's full method reference with behavior notes.
  dev-workflow.md        How to actually write and test a plugin (there's no sandbox —
                         your dev folder is a real installation's plugins/ directory).
examples/
  signal_statistics/     A real, working reference plugin, copied from MDF-Viewer's own repo.
CLAUDE.md        If you're using Claude Code: read this first. Interviews you about
                 what your plugin should do before generating any code.
```

## Quick start

1. Read `docs/plugin-contract.md` and `docs/plugin-context.md` — together, they cover everything a plugin can do.
2. Read `docs/dev-workflow.md` for how to actually run and iterate on a plugin (short version: your plugin's folder *is* a real MDF-Viewer installation's `plugins/<name>/` directory — there's no separate dev sandbox).
3. Point your editor/type-checker at `stubs/` for autocomplete while you write.
4. Look at `examples/signal_statistics/` for a complete, working reference.

If you're using Claude Code (or a similar AI coding assistant) to help write your plugin, open this repo with it — `CLAUDE.md` is written to interview you about what your plugin should do before generating any code, rather than guessing from an under-specified request.

## Keeping this SDK up to date

The stubs here are hand-maintained against MDF-Viewer's real `mdf_viewer/plugin_api/` package, as a manual step in that repo's release checklist whenever its public surface changes. If something here looks stale or wrong against a real installation's actual behavior, please open an issue.

## Relationship to the main MDF-Viewer repo

This is a separate repo, not a subfolder of [andalf-74/MDF-Viewer](https://github.com/andalf-74/MDF-Viewer) — it has its own history and its own issues, scoped purely to "help someone write a plugin." Bugs in MDF-Viewer itself (including in the real `plugin_api` implementation this documents) belong in the main repo, not here.

## License

[MIT](LICENSE) — distinct from MDF-Viewer itself (GPL-3.0-only, required by its use of PyQt6): this SDK is stubs, documentation, and one small example, with no runtime logic, so it's licensed to be freely reused with minimal friction.
