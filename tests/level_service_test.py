import pytest
import numpy as np
from unittest.mock import MagicMock
from model.service.level_service import LevelService


def test_get_levels_amount_and_retrieval() -> None:
    repo = MagicMock()
    repo.get_all_levels.return_value = ['L1','L2','L3']
    service = LevelService(repo)
    assert service.get_levels_amount() == 3
    assert service.get_all_levels() == ['L1','L2','L3']
    repo.get_level_by_number.return_value = 'LV'
    assert service.get_level_by_number(5) == 'LV'


class DummyLevel:
    def __init__(self, dimensions: list[int], solution_mask_array: list[list[int]], total_elements: int) -> None:
        self.dimensions = dimensions
        self.total_elements = total_elements
        self.solution_mask_array = np.array(solution_mask_array)


@pytest.fixture
def service_2d() -> LevelService:
    repo = MagicMock()
    dummy = DummyLevel(
        dimensions=[2, 3],
        solution_mask_array=[[0, 2, 0], [0, 2, 0]],
        total_elements=6
    )
    repo.get_level_by_number.return_value = dummy
    return LevelService(repo)

@pytest.fixture
def service_1d() -> LevelService:
    repo = MagicMock()
    dummy = DummyLevel(
        dimensions=[5],
        solution_mask_array=[0, 2, 0, 2, 0],
        total_elements=5
    )
    repo.get_level_by_number.return_value = dummy
    return LevelService(repo)

@pytest.fixture
def service_3d() -> LevelService:
    repo = MagicMock()
    dummy = DummyLevel(
        dimensions=[2, 3, 2],
        solution_mask_array=[[[0, 2], [2, 2], [2, 0]], [[0 ,0], [0, 0], [0, 0]]],
        total_elements=12
    )
    repo.get_level_by_number.return_value = dummy
    return LevelService(repo)


def test_get_solution_mask_array_none(service_2d: LevelService) -> None:
    service_2d._level_repo.get_level_by_number.return_value = None
    assert service_2d.get_solution_mask_array(1) is None

def test_get_solution_mask_array_valid(service_2d: LevelService) -> None:
    arr = service_2d.get_solution_mask_array(1)
    expected = np.array([[0, 2, 0], [0, 2, 0]])
    assert isinstance(arr, np.ndarray)
    assert np.array_equal(arr, expected)


def test_correct_solution(service_2d: LevelService) -> None:
    user_code = ":,1"
    is_correct, codes, error_msg = service_2d.check_user_solution(1, user_code)
    assert is_correct
    expected = np.array([[0, 3, 0],
                         [0, 3, 0]])
    assert np.array_equal(codes, expected)
    assert error_msg is None

def test_missing_selection(service_2d: LevelService) -> None:
    user_code = "0,1"
    is_correct, codes, error_msg = service_2d.check_user_solution(1, user_code)
    assert not is_correct
    assert codes.flatten()[4] == 2
    assert error_msg is None 

def test_extra_selection(service_2d: LevelService) -> None:
    user_code = "[0,0,1], [1,2,1]"
    is_correct, codes, error_msg = service_2d.check_user_solution(1, user_code)
    assert not is_correct
    assert codes.flatten()[2] == 1
    assert error_msg is None

def test_invalid_chars(service_2d: LevelService) -> None:
    user_code = "[1:3, 2A:5]"
    is_correct, codes, error_msg = service_2d.check_user_solution(1, user_code)
    assert not is_correct and codes is None
    assert error_msg == "Invalid input format. You can use only digits, brackets [](), commas, colons, whitespace, and hyphens."

def test_shape_mismatch(service_2d: LevelService) -> None:
    user_code = "[1, 4, 5]"
    is_correct, codes, error_msg = service_2d.check_user_solution(1, user_code)
    assert not is_correct and codes is None
    assert error_msg.startswith("Error evaluating expression: ")

def test_nonexistent_level(service_2d: LevelService) -> None:
    service_2d._level_repo.get_level_by_number.return_value = None
    is_correct, codes, error_msg = service_2d.check_user_solution(99, "[0]")
    assert not is_correct and codes is None
    assert error_msg == "Server problem. Such level does not exist."

def test_eval_error_malformed(service_2d: LevelService) -> None:
    is_correct, codes, error_msg = service_2d.check_user_solution(1, "[1,-]")
    assert not is_correct and codes is None
    assert error_msg.startswith("Error evaluating expression:")

@pytest.mark.parametrize("user_code, expected_mask, expected_correct", [
    # poprawne zaznaczenie kolumny 1
    (":,1",      [[0, 3, 0], [0, 3, 0]], True),
    # brak zaznaczenia indeksu 4
    ("[1]",      [[0, 2, 0], [1, 3, 1]], False),
    # mieszany slice i lista
    ("[0,1],1:2",[[0, 3, 0], [0, 3, 0]], True),
])
def test_various_solutions(service_2d: LevelService, user_code: str, expected_mask: list[list[int]], expected_correct: bool) -> None:
    is_correct, codes, error_msg = service_2d.check_user_solution(1, user_code)
    assert is_correct == expected_correct
    assert error_msg is None
    assert np.array_equal(codes, np.array(expected_mask))


@pytest.mark.parametrize("user_code, expected_mask, expected_correct", [
    ("[1,3]",   [0, 3, 0, 3, 0], True),
    (":",     [1, 3, 1, 3, 1], False), 
    ("[]",      [0, 2, 0, 2, 0], False), 
    ("[0,1,2,3,4]", [1, 3, 1, 3, 1], False),
])
def test_1d_various(service_1d: LevelService, user_code: str, expected_mask: list[int], expected_correct: bool) -> None:
    is_correct, codes, error_msg = service_1d.check_user_solution(1, user_code)
    assert is_correct == expected_correct
    assert error_msg is None
    assert np.array_equal(codes.flatten(), np.array(expected_mask))

def test_1d_invalid_indices(service_1d: LevelService) -> None:
    user_code = "1,3"
    is_correct, codes, error_msg = service_1d.check_user_solution(1, user_code)
    assert not is_correct and codes is None
    assert error_msg.startswith("Error evaluating expression:")


@pytest.mark.parametrize("user_code, selected_indices, expected_correct", [
    ("0,[0,1,1,2],[1,0,1,0]", [1, 2, 3, 4], True),
    (":,0", [0, 1, 6, 7], False),   
    (":,1", [2, 3, 8, 9], False),  
    ("0,1,:", [2, 3], False),
    ("[0]", list(range(6)), False),
    ("[]", [], False),
    ("[0,1]", list(range(12)), False),
    (":", list(range(12)), False),
])
def test_3d_various(service_3d: LevelService, user_code: str, selected_indices: list[int], expected_correct: bool, should_select: list[int] = [1, 2, 3, 4]) -> None:
    is_correct, codes, error_msg = service_3d.check_user_solution(1, user_code)
    assert is_correct == expected_correct

    flat = codes.flatten()
    for idx in selected_indices:
        if expected_correct:
            assert flat[idx] == 3
        else:
            if idx in should_select:
                assert flat[idx] == 3
            else:
                assert flat[idx] in (1, 2)
    assert error_msg is None
