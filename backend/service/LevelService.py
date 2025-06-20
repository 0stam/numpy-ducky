from backend.repository.LevelRepository import LevelRepository
from backend.model.Level import Level
from typing import Tuple, List
import numpy as np
import re


class LevelService:
    def __init__(self, level_repo: LevelRepository) -> None:
        self._level_repo = level_repo


    def get_levels_amount(self) -> int:
        return len(self._level_repo.get_all_levels())

    def get_all_levels(self) -> List[Level]:
        return self._level_repo.get_all_levels()

    def get_level_by_number(self, level_number: int) -> Level | None:
        return self._level_repo.get_level_by_number(level_number)
    
    def get_solution_mask_array(self, level_number: int) -> np.ndarray | None:
        if not self._level_repo.get_level_by_number(level_number):
            return None
        return self._level_repo.get_level_by_number(level_number).solution_mask_array
    

    def check_user_solution(self, level_number: int, user_code: str) -> Tuple[bool, np.ndarray]:
        level = self._level_repo.get_level_by_number(level_number)
        if not level:
            # or raise ValueError("Level not found")
            return False, np.array([])
        
        regex_pattern = r'[\d\[\]\(\),:\s-]+'           # dodac mozliwosc podania pustego stringu
        if not re.fullmatch(regex_pattern, user_code):
            # or raise ValueError("Invalid characters in user code")
            return False, np.array([])
    

        ## Tworzenie tablicy numpy 0 do ilosc_elem - 1
        base_array = np.arange(level.total_elements).reshape(level.dimensions)
        print(base_array)

        ## wykonac kod - elemnty jakie user dostanie
        try:
            expression = f"base_array{user_code}"
            selected_fragments = eval(expression, {"__builtins__": None, "np": np}, {"base_array": base_array})
        except Exception as e:
            # raise ValueError(f"Invalid slicing expression: {e}")
            return False, np.array([])


        ## splaczenie wyniku - dostaje liste elementow
        selected_elements = selected_fragments.flatten()
        print(selected_elements)

        ## porownanie z solution i tworzenie tablicy wynikowej

        user_mask = np.zeros(level.total_elements, dtype=int)
        user_mask[selected_elements] = 1
        level_mask = level.solution_mask_array

        choice_codes_array = level_mask * 2 + user_mask
        choice_codes_array = choice_codes_array.reshape(level.dimensions)
        is_correct_solution = np.array_equal(user_mask, level_mask)

        return is_correct_solution, choice_codes_array


        





if __name__ == "__main__":
    level_repo = LevelRepository("backend/data/levels.json")
    level_service = LevelService(level_repo)

    print(level_service.check_user_solution(1, "[1:3, 2:5]"))
    print(level_service.check_user_solution(4, "[1:3, 2:]"))
    print(level_service.check_user_solution(4, "[1:3, 1:3]"))    
