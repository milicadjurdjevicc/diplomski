from abc import ABC, abstractmethod
from typing import Any

from hash_functions import HashFunction


class HashCollisionSolver(ABC):

    @abstractmethod
    def solve_collision(self, keys, key: Any, entry: int) -> int | None:
        pass

    @abstractmethod
    def find(self, keys, key: int, entry: int)-> int | None:
        pass


class RehashProbingSolver(HashCollisionSolver):

    def __init__(self, hashfuncton: HashFunction):
        self.hashfuncton = hashfuncton

    def solve_collision(self, keys, key: int, entry: int)-> int | None:
        pass

    def find(self, keys, key: int, entry: int)-> int | None:
        pass

class DoubleHashingCollisionSolver(HashCollisionSolver):

    def __init__(self, hashfunction: HashFunction):
        self.hashfunction = hashfunction

    def solve_collision(self, keys, key: int, entry: int)-> int | None:
        pass

    def find(self, keys, key: int, entry: int)-> int | None:
        pass


#pokriva i razdvojene sekvence
class LinearProbingCollisionSolver(HashCollisionSolver):

    def __init__(self, step: int = 1, alt_step: int = 0):
        self.step = step
        self.alt_step = alt_step

    def solve_collision(self, keys, key: int, entry: int)-> int | None:
        pass

    def find(self, keys, key: int, entry: int)-> int | None:
        pass


class QuadraticProbingCollisionSolver(HashCollisionSolver):

    def solve_collision(self, keys, key: int, entry: int)-> int | None:
        pass

    def find(self, keys, key: int, entry: int)-> int | None:
        pass
