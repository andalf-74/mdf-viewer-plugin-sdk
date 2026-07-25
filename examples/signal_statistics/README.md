# Signal Statistics — worked reference example

Copied verbatim from [`plugins/signal_statistics/`](https://github.com/andalf-74/MDF-Viewer/tree/main/plugins/signal_statistics) in the main MDF-Viewer repo — this is real, working, currently-shipping-in-dev-mode plugin code, not a simplified teaching version.

Worth reading end to end as a template even if your own plugin's logic is unrelated — it shows the overall shape of a plugin: metadata, `activate()` registering one thing, a lazily-built dock widget, one event subscription (`on_selection_changed`), and using `PluginContext.get_samples()`.

This copy can go stale relative to the real file as MDF-Viewer evolves — if you're building something serious, cross-check against the live version in the main repo linked above.
