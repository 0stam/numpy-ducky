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
    

    def check_user_solution(self, level_number: int, user_code: str) -> Tuple[bool, np.ndarray | None, str | None]:
        level = self._level_repo.get_level_by_number(level_number)
        if not level:
            return False, None, "Server problem. Such level does not exist."
        
        if not user_code:
            return False, None, "User code cannot be empty."
        
        regex_pattern = r'[\d\[\]\(\),:\s-]+'           
        if not re.fullmatch(regex_pattern, user_code):
            return False, None, "Invalid input format. You can use only digits, brackets [](), commas, colons, whitespace, and hyphens."
    
        base_array = np.arange(level.total_elements).reshape(level.dimensions)

        try:
            expression = f"base_array[{user_code}]"
            selected_fragments = eval(expression, {"__builtins__": None, "np": np}, {"base_array": base_array})
        except Exception as e:
            return False, None, f"Error evaluating expression: {str(e)}"

        selected_elements = selected_fragments.flatten()

        user_mask = np.zeros(level.total_elements, dtype=int)
        user_mask[selected_elements] = 1
        level_mask = level.solution_mask_array.flatten()

        choice_codes_array = level_mask + user_mask
        choice_codes_array = choice_codes_array.reshape(level.dimensions)
        is_correct_solution = np.array_equal(user_mask * 2, level_mask)

        return is_correct_solution, choice_codes_array, None


        





if __name__ == "__main__":
    level_repo = LevelRepository("levels/levels.json")
    level_service = LevelService(level_repo)

    print(level_service.check_user_solution(0, "[1:3, 2:5]"))
    print(level_service.check_user_solution(3, "[1:3, 2:]"))
    print(level_service.check_user_solution(3, "[1:3, 1:3]"))    
