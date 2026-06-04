import math
from abc import ABC, abstractmethod
from typing import Any


class HashFunction(ABC):

    @abstractmethod
    def hash(self, key: int, hash_capacity: int) -> int:
        pass


class DivisionHashFunction(HashFunction):

    def __init__(self, add_number: int = 0, mul_number: int = 1):
        self.add_number = add_number
        self.mul_number = mul_number

    def hash(self, key: int, hash_capacity: int) -> int:
        pass
        #return (self.mul_number * obj + self.add_number) % self.n


class MultiplicativeHashFunction(HashFunction):

    def __init__(self, c: int):
        # 0 < c < 1
        self.c = c

    def hash(self, key: int, hash_capacity: int) -> int:
        pass
        # temp = self.c ** obj
        # temp = math.floor(temp*10)
        # return math.floor(self.n * temp)


class MeanSquareHashFunction(HashFunction):

    def hash(self, key: int, hash_capacity: int) -> int:
        pass


class ConstructionHashFunction(HashFunction):

    def __init__(self, group_length: int):
        self.group_length = group_length

    def hash(self, key: int, hash_capacity: int) -> int:
        pass


class BaseConversionHashFunction(HashFunction):

    def __init__(self, init_base: int,  final_base: int):
        self.init_base = init_base
        self.final_base = final_base

    def hash(self, key: int, hash_capacity: int) -> int:
        pass

