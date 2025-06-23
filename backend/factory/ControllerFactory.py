from backend.controller.LevelController import LevelController
from backend.service.LevelService import LevelService
from backend.repository.LevelRepository import LevelRepository
from pathlib import Path

from utils.paths import get_asset_path


class ControllerFactory:

    @staticmethod
    def create_level_controller() -> LevelController:
        levels_json_path = get_asset_path("levels/levels.json")

        level_repo = LevelRepository(str(levels_json_path))
        level_service = LevelService(level_repo)
        level_controller = LevelController(level_service)

        return level_controller
