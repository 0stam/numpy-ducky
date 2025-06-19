from backend.service.LevelService import LevelService
from backend.model.Level import Level


class LevelController:
    def __init__(self, level_service: LevelService) -> None:
        self._level_service = level_service

    
    def get_level_detail(self, level_id: int) -> Level | None:
        return self._level_service.get_level_by_id(level_id)


    def check_user_solution(self, level_id: int, user_code: str):
        pass