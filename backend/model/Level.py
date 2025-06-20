from typing import List, Any, Tuple
import numpy as np

class Level:
    def __init__(self, name: str, description: str, dimensions: List[int], solution: List[int], axes_order: List[Any] = None) -> None:
        self.name: str = name
        self.description: str = description
        self.dimensions: Tuple[int] = tuple(dimensions)
        self.solution: List[int] = solution
        self.axes_order: List[Any] = axes_order

        self.total_elements: int = int(np.prod(self.dimensions))
        self.solution_mask_array: np.ndarray = np.zeros(self.total_elements, dtype=int)
        self.solution_mask_array[solution] = 1              # 2 ?? - zalezy jak wyswietlamy w wizualizacji
        self.solution_mask_array = self.solution_mask_array.reshape(self.dimensions)

    def __str__(self):
        return f"Level{self.name} - {self.description}"

    def __repr__(self):
        return f"Level('{self.name}', '{self.description}')"