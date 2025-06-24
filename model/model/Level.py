from typing import List, Tuple, Sequence, Optional
import numpy as np

class Level:
    def __init__(self, description: str, dimensions: List[int], solution: List[int], axis_order: List[int] = None) -> None:
        self.description: str = description
        self.dimensions: Tuple[int] = tuple(dimensions)
        self.solution: List[int] = solution
        self.axis_order: Optional[Sequence[int]] = axis_order

        self.total_elements: int = int(np.prod(self.dimensions))
        self.solution_mask_array: np.ndarray = np.zeros(self.total_elements, dtype=int)
        self.solution_mask_array[solution] = 2
        self.solution_mask_array = self.solution_mask_array.reshape(self.dimensions)

    def __str__(self) -> str:
        return f"Level{self.name} - {self.description}"

    def __repr__(self) -> str:
        return f"Level('{self.name}', '{self.description}')"