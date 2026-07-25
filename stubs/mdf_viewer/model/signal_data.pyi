import numpy as np

class SignalData:
    """Raw measurement data: timestamps paired with sample values.

    timestamps and samples must have the same length — constructing one
    with mismatched lengths raises ValueError at runtime (not enforced by
    this stub). This is what a virtual signal's resolver() must return
    the first half of, alongside a SignalMetadata.
    """

    timestamps: np.ndarray
    samples: np.ndarray

    def __init__(self, timestamps: np.ndarray, samples: np.ndarray) -> None: ...
