from typing import Any

class SignalMetadata:
    """Descriptive metadata for a single MDF channel (or virtual signal).

    Frozen dataclass — every field is read-only. You'll construct one
    yourself when building a virtual signal's resolver() return value;
    only name/unit/comment matter for that case, since
    VirtualMeasurementLoader fills in group_index/channel_index itself.
    """

    name: str
    unit: str
    comment: str
    sample_count: int | None
    min_value: float | None
    max_value: float | None
    group_index: int | None
    channel_index: int | None
    group_name: str
    data_type: str
    is_integer: bool
    raster_s: float | None
    enum_map: dict[int, str]
    extra: dict[str, Any]

    def __init__(
        self,
        name: str,
        unit: str = ...,
        comment: str = ...,
        sample_count: int | None = ...,
        min_value: float | None = ...,
        max_value: float | None = ...,
        group_index: int | None = ...,
        channel_index: int | None = ...,
        group_name: str = ...,
        data_type: str = ...,
        is_integer: bool = ...,
        raster_s: float | None = ...,
        enum_map: dict[int, str] | None = ...,
        extra: dict[str, Any] | None = ...,
    ) -> None: ...
