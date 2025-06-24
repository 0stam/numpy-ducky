import pytest
import numpy as np
from unittest.mock import MagicMock
from model.controller.level_controller import LevelController
from model.model.level import Level


@pytest.fixture
def dummy_level() -> Level:
    return Level(description="desc", dimensions=[2,2], solution=[0], axis_order=None)

@pytest.fixture
def service_mock(dummy_level: int) -> MagicMock:
    svc = MagicMock()
    svc.get_levels_amount.return_value = 5
    svc.get_level_by_number.return_value = dummy_level
    svc.get_solution_mask_array.return_value = np.array([[0,1],[1,0]])
    svc.check_user_solution.return_value = (True, np.array([[0,3],[3,0]]), None)
    return svc

@pytest.fixture
def controller(service_mock: MagicMock) -> LevelController:
    return LevelController(service_mock)



def test_get_levels_amount_calls_service(controller: LevelController, service_mock: MagicMock) -> None:
    amount = controller.get_levels_amount()
    service_mock.get_levels_amount.assert_called_once()
    assert amount == 5


def test_get_level_detail_calls_service(controller: LevelController, service_mock: MagicMock, dummy_level: Level) -> None:
    level = controller.get_level_detail(2)
    service_mock.get_level_by_number.assert_called_once_with(2)
    assert level is dummy_level


def test_get_solution_mask_array_calls_service(controller: LevelController, service_mock: MagicMock) -> None:
    array = controller.get_solution_mask_array(3)
    service_mock.get_solution_mask_array.assert_called_once_with(3)
    assert isinstance(array, np.ndarray)
    assert array.shape == (2,2)


def test_check_user_solution_calls_service(controller: LevelController, service_mock: MagicMock) -> None:
    result = controller.check_user_solution(1, "[1]")
    service_mock.check_user_solution.assert_called_once_with(1, "[1]")
    assert isinstance(result, tuple) and len(result) == 3
    is_correct, codes, error_msg = result
    assert is_correct is True
    assert codes.tolist() == [[0,3],[3,0]]
    assert error_msg is None


def test_get_level_detail_not_found(service_mock: MagicMock) -> None:
    service_mock.get_level_by_number.return_value = None
    controller = LevelController(service_mock)
    assert controller.get_level_detail(99) is None
    service_mock.get_level_by_number.assert_called_with(99)


def test_get_solution_mask_array_none(service_mock: MagicMock) -> None:
    service_mock.get_solution_mask_array.return_value = None
    ctrl = LevelController(service_mock)
    assert ctrl.get_solution_mask_array(0) is None
