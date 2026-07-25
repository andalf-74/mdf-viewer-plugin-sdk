from enum import Enum

class CursorMode(Enum):
    """The three states cycled by the Cursor Toggle toolbar button.

    Appears in PluginContext.cursor_positions (PluginTabCursor.mode) and
    in a cursor_moved event's PluginCursorMovedEvent.mode.
    """

    HIDDEN = ...
    ONE = ...
    TWO = ...
