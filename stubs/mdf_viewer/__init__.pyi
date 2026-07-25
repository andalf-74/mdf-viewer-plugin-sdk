# Placeholder — existence, not content, matters here. `import
# mdf_viewer.plugin_api.plugin` walks every parent package's __init__
# first, so this file just needs to exist for the import path to resolve
# under static tooling. It is never executed for real: a plugin only ever
# runs inside a real MDF-Viewer installation, never standalone.
