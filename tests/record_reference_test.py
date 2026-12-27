import numpy as np
import pytest

from model.repository.level_repository import LevelRepository
from model.service.level_service import LevelService
from tools.record_reference import HANDWRITTEN, LEVEL_ANSWERS, SHAPES, record


class StubLevel:
    def __init__(self, dimensions: list[int]) -> None:
        self.dimensions = tuple(dimensions)
        self.total_elements = int(np.prod(dimensions))
        self.solution_mask_array = np.zeros(self.dimensions, dtype=int)


class StubRepository:
    def __init__(self, dimensions: list[int]) -> None:
        self.level = StubLevel(dimensions)

    def get_level_by_number(self, _: int) -> StubLevel:
        return self.level


@pytest.mark.parametrize("dimensions", SHAPES)
@pytest.mark.parametrize("code", HANDWRITTEN, ids=lambda code: ascii(code[:12]))
def test_agrees_with_original_service(dimensions: list[int], code: str) -> None:
    service = LevelService(StubRepository(dimensions))

    try:
        _, codes, error = service.check_user_solution(0, code)
    except Exception as exception:  # The original doesn't handle these at all
        codes, error = None, f"Error evaluating expression: {exception}"

    expected = error if codes is None else np.flatnonzero(codes).tolist()
    assert record(dimensions, code) == expected


def test_every_level_has_a_correct_answer() -> None:
    levels = LevelRepository("assets/levels/levels.json").get_all_levels()
    assert len(LEVEL_ANSWERS) == len(levels)

    for level, answer in zip(levels, LEVEL_ANSWERS):
        assert record(list(level.dimensions), answer) == sorted(level.solution)
