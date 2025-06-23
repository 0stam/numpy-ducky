from backend.controller.LevelController import LevelController
from backend.service.LevelService import LevelService
from backend.repository.LevelRepository import LevelRepository
from pathlib import Path


class ControllerFactory:

    @staticmethod
    def create_level_controller() -> LevelController:
        parent_dir_path = Path(__file__).resolve().parent.parent.parent
        levels_json_path = parent_dir_path / "assets" / "levels" / "levels.json"

        level_repo = LevelRepository(str(levels_json_path))
        level_service = LevelService(level_repo)
        level_controller = LevelController(level_service)

        return level_controller
