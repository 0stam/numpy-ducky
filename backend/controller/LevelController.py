from backend.service.LevelService import LevelService
from backend.model.Level import Level
from typing import Tuple
import numpy as np


class LevelController:
    def __init__(self, level_service: LevelService) -> None:
        self._level_service = level_service


    def get_levels_amount(self) -> int:
        return self._level_service.get_levels_amount()

    
    def get_level_detail(self, level_number: int) -> Level | None:
        return self._level_service.get_level_by_number(level_number)


    def get_solution_mask_array(self, level_number: int) -> np.ndarray | None:
        return self._level_service.get_solution_mask_array(level_number)


    def check_user_solution(self, level_number: int, user_code: str) -> Tuple[bool, np.ndarray | None, str | None]:
        return self._level_service.check_user_solution(level_number, user_code)