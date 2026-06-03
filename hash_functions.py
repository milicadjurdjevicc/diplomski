import math
from abc import ABC, abstractmethod
from typing import Any


class HashFunction(ABC):

    @abstractmethod
    def hash(self, key: Any) -> int:
        pass


class DivisionHashFunction(HashFunction):

    def __init__(self, n: int,  add_number: int = 0, mul_number: int = 1):
        self.n = n
        self.add_number = add_number
        self.mul_number = mul_number

    def hash(self, key: Any) -> int:
        pass
        #return (self.mul_number * obj + self.add_number) % self.n


class MultiplicativeHashFunction(HashFunction):

    def __init__(self, n: int, c: int):
        self.n = n
        # 0 < c < 1
        self.c = c

    def hash(self, key: Any) -> int:
        pass
        # temp = self.c ** obj
        # temp = math.floor(temp*10)
        # return math.floor(self.n * temp)


class MeanSquareHashFunction(HashFunction):

    def __init__(self, n: int):
        #n je velicina hes tabele!!!
        self.n = n

    def hash(self, key: Any) -> int:
        pass


class ConstructionHashFunction(HashFunction):

    def __init__(self, n: int, groupLength: int):
        self.n = n
        self.groupLength = groupLength

    def hash(self, key: Any) -> int:
        pass


class BaseConversionHashFunction(HashFunction):

    def __init__(self, init_base: int,  final_base: int):
        self.init_base = init_base
        self.final_base = final_base

    def hash(self, key: Any) -> int:
        pass


class AlgebraCodingHashFunction(HashFunction):

    def __init__(self):
        #potreban je polinom !!!
        pass

    def hash(self, key: Any) -> int:
        pass


class SprugnoliHashFunction1(HashFunction):

    def __init__(self, s: int, d: int):
        self.s = s
        self.d = d

    def hash(self, key: Any) -> int:
        pass
        # return (obj + self.s) / self.d


class SprugnoliHashFunction2(HashFunction):

    def __init__(self, s: int, d: int, r: int,  x:int):
        self.s = s
        self.d = d
        self.r = r
        self.x = x

    def hash(self, key: Any) -> int:
        pass
        # return ((self.r + self.s* obj) %self.x)/self.d


class JaeschkeHashFunction1(HashFunction):

    def __init__(self, c: int, d: int, e:int, n:int):
        self.e =e
        self.d = d
        self.c = c
        self.n = n

    def hash(self, key: Any) -> int:
        pass
        # return (self.c/(self.d * obj + self.e))%self.n