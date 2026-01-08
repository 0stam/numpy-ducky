from typing import Tuple, Callable, Optional, Sequence, Any
import numpy as np

def get_axis_remap(arr: np.ndarray, ax_order: Optional[Sequence[int]]=None, base_ax_names: Sequence[str]=["X", "Y", "Z"]) -> Tuple[Tuple[int, ...], Tuple[str, ...], Callable[..., Any]]:
    if not ax_order:
        ax_order = [i for i in range(arr.ndim)]

    if len(ax_order) != arr.ndim:
        raise ValueError("Incorrect axis count")

    if len(set(ax_order)) != len(ax_order):
        raise ValueError("Duplicate axis")
    
    if max(ax_order) >= arr.ndim or min(ax_order) < 0:
        raise ValueError("Axis idx out of bounds")

    if len(ax_order) > len(base_ax_names):
        raise ValueError("Not enough base axis names")

    new_shape = tuple(arr.shape[ax] for ax in ax_order)
    new_ax_names = tuple(base_ax_names[ax] for ax in ax_order)

    def getElement(*idx: int) -> Any:
        remapped_idx = tuple(idx[ax_order.index(i)] for i in range(len(idx)))

        return arr[remapped_idx]

    return new_shape, new_ax_names, getElement

