import os
import json
from backend.model.Level import Level
from typing import Optional


class LevelRepository:

    def __init__(self, path_to_json_db_file: str) -> None:
        if not os.path.exists(path_to_json_db_file):
            raise FileNotFoundError(f"Database file {path_to_json_db_file} does not exist.")
        
        with open(path_to_json_db_file, 'r', encoding='utf-8') as file:
            raw = json.load(file)

        self._levels = []
        for item in raw:
            level = Level(
                level_id=item['id'],
                name=item['name'],
                description=item['description'],
                dimensions=item['dimensions'],
                solution=item['solution'],
                axes_order=item.get('axes_order', None)
            )
            self._levels.append(level)


    def get_all_levels(self):
        return self._levels.copy()
    
    def get_level_by_id(self, level_id: int) -> Optional[Level]:
        for level in self._levels:
            if level.level_id == level_id:
                return level
        return None