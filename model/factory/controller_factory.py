from model.controller.level_controller import LevelController
from model.service.level_service import LevelService
from model.repository.level_repository import LevelRepository

from utils.paths import get_asset_path


class ControllerFactory:

    @staticmethod
    def create_level_controller() -> LevelController:
        levels_json_path = get_asset_path("levels/levels.json")

        level_repo = LevelRepository(str(levels_json_path))
        level_service = LevelService(level_repo)
        level_controller = LevelController(level_service)

        return level_controller
