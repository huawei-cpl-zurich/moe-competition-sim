"""Utilities for loading simulator trace arrays."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np


PICKLE_FALLBACK_ERRORS = (
    "Object arrays cannot be loaded when allow_pickle=False",
    "Array can't be memory-mapped: Python objects in dtype.",
    "Cannot load file containing pickled data when allow_pickle=False",
)


def _is_pickle_fallback_error(exc: ValueError) -> bool:
    message = str(exc)
    if any(error in message for error in PICKLE_FALLBACK_ERRORS):
        return True
    return "pickle" in message.lower() and "trust" in message.lower()


def _coerce_numeric_array(trace: Any, path: Path) -> np.ndarray:
    array = np.asarray(trace)
    if array.dtype == object:
        array = np.asarray(array.tolist())
    if array.dtype == object or not np.issubdtype(array.dtype, np.number):
        raise ValueError(f"trace must contain numeric data: {path}")
    if array.ndim != 3:
        raise ValueError(f"trace must be a 3D array, got shape {array.shape}: {path}")
    return np.array(array, copy=True)


def load_numeric_trace(
    path: str | Path,
    *,
    max_iters: int | None = None,
    replace_zeros: bool = True,
) -> np.ndarray:
    """Load a numeric 3D trace, falling back to pickle only when needed."""
    trace_path = Path(path)
    if not trace_path.exists():
        raise FileNotFoundError(f"missing trace: {trace_path}")

    try:
        loaded = np.load(trace_path, mmap_mode="r")
    except ValueError as exc:
        if not _is_pickle_fallback_error(exc):
            raise
        loaded = np.load(trace_path, allow_pickle=True)

    if max_iters is not None:
        loaded = loaded[:max_iters]

    trace = _coerce_numeric_array(loaded, trace_path)
    if replace_zeros:
        trace[trace == 0] = 1
    return trace
