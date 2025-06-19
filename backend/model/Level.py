from typing import List, Any

class Level:
    def __init__(self, level_id: int, name: str, description: str, dimensions: List[int], solution: List[int], axes_order: List[Any] = None) -> None:
        self.level_id: int = level_id
        self.name: str = name
        self.description: str = description
        self.dimensions: List[int] = dimensions
        self.solution: List[int] = solution
        self.axes_order: List[Any] = axes_order

    def __str__(self):
        return f"Level {self.level_id}: {self.name} - {self.description}"

    def __repr__(self):
        return f"Level({self.level_id}, '{self.name}', '{self.description}')"