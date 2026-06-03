from abc import ABC, abstractmethod
from typing import Any

from hash_functions import HashFunction


class HashCollisionSolver(ABC):

    @abstractmethod
    def solve_collision(self, hash_arr, key: Any, entry: int):
        pass


class RehashingCollisionSolver(HashCollisionSolver):

    def __init__(self, hashfuncton: HashFunction):
        self.hashfuncton = hashfuncton

    def solve_collision(self, hash_arr, key: Any, entry: int):
        pass


#pokriva i razdvojene sekvence
class LinearSearchCollisionSolver(HashCollisionSolver):

    def __init__(self, step: int, alt_step: int = 0):
        self.step = step
        if alt_step:
            self.alt_step = alt_step


    def solve_collision(self, hash_arr, key: Any, entry: int):
        pass


class SquareSearchCollisionSolver(HashCollisionSolver):

    def solve_collision(self, hash_arr, key: Any, entry: int):
        pass


class SecondaryHashCollisionSolver(HashCollisionSolver):

    def __init__(self, hashfunction: HashFunction):
        self.secondhash = hashfunction

    def solve_collision(self, hash_arr, key: Any, entry: int):
        pass


class SeparateChainingCollisionSolver(HashCollisionSolver):

    def solve_collision(self, hash_arr, key: Any, entry: int):
        return -1


class UnitedChainCollisionSolver(HashCollisionSolver):

    def solve_collision(self, hash_arr, key: Any, entry: int):
        pass


