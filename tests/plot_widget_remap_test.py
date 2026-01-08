import pytest
import numpy as np
from view.visualization.plotter_widget import PlotterWidget


def test_no_axis_order_returns_original_shape_and_names() -> None:
    arr = np.zeros((2, 3))
    shape, names, get_elem = PlotterWidget.get_axis_remap(arr)
    
    assert shape == (2, 3)
    assert names == ("X", "Y")
    assert get_elem(1, 2) == arr[1, 2]

def test_axis_order_applied_correctly_2d() -> None:
    arr = np.array([[10, 20], [30, 40]])
    shape, names, get_elem = PlotterWidget.get_axis_remap(arr, ax_order=[1, 0])

    assert shape == (2, 2)
    assert names == ("Y", "X")
    assert get_elem(1, 0) == arr[0, 1]  # remapped: [1, 0] → [0, 1]

def test_axis_order_applied_correctly_3d() -> None:
    arr = np.arange(2*3*4).reshape(2, 3, 4)
    shape, names, get_elem = PlotterWidget.get_axis_remap(arr, ax_order=[2, 0, 1])

    assert shape == (4, 2, 3)
    assert names == ("Z", "X", "Y")
    i, j, k = 2, 0, 1
    assert get_elem(i, j, k) == arr[j, k, i]  # remap [2,0,1] → arr[0,1,2]

def test_get_element_callable_works_correctly() -> None:
    arr = np.array([[5, 6], [7, 8]])
    shape, names, get_elem = PlotterWidget.get_axis_remap(arr, ax_order=[1, 0])

    for x in range(2):
        for y in range(2):
            assert get_elem(x, y) == arr[y, x]

def test_axis_order_shorter_than_base_names() -> None:
    arr = np.ones((3, 2))
    shape, names, _ = PlotterWidget.get_axis_remap(arr, ax_order=[1, 0], base_ax_names=["A", "B", "C"])
    assert names == ("B", "A")

def test_incorrect_axis_count_raises() -> None:
    arr = np.ones((3, 2, 5))
    with pytest.raises(ValueError):
        PlotterWidget.get_axis_remap(arr, ax_order=[1, 0])
    
    arr = np.ones((8, 2))
    with pytest.raises(ValueError):
        PlotterWidget.get_axis_remap(arr, ax_order=[2, 1, 0])

def test_duplicate_ax_raises():
    arr = np.ones((3, 4))
    with pytest.raises(ValueError):
        PlotterWidget.get_axis_remap(arr, ax_order=[0, 0])

def test_ax_idx_out_of_bounds_rises():
    arr = np.ones((4, 7, 2))
    with pytest.raises(ValueError):
        PlotterWidget.get_axis_remap(arr, ax_order=[0, 3, 1])

    with pytest.raises(ValueError):
        PlotterWidget.get_axis_remap(arr, ax_order=[0, 1, -1])

def test_axis_order_with_invalid_axis_raises() -> None:
    arr = np.ones((2, 2))
    with pytest.raises(ValueError):
        PlotterWidget.get_axis_remap(arr, ax_order=[0, 2])  # axis 2 doesn't exist

def test_base_ax_names_shorter_than_ndim_raises() -> None:
    arr = np.zeros((3, 3, 3))
    with pytest.raises(ValueError):
        PlotterWidget.get_axis_remap(arr, ax_order=None, base_ax_names=["A", "B"])

def test_base_ax_names_longer_than_ndim_is_safe() -> None:
    arr = np.zeros((3,))
    shape, names, _ = PlotterWidget.get_axis_remap(arr, ax_order=None, base_ax_names=["A", "B", "C", "D"])
    assert names == ("A",)
