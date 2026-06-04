from abc import ABC, abstractmethod
from typing import Any

from hash_collision_solver import HashCollisionSolver, LinearProbingCollisionSolver
from hash_functions import HashFunction, DivisionHashFunction


class HashTable(ABC):

    def __init__(self, size:int,
                 hashfunction: HashFunction = DivisionHashFunction(), #dodaj podrazumevano
                 ):
        self.keys = [None for i in range(size)]
        self.values = [None for i in range(size)]
        self.size = 0
        self.capacity = size
        self.hashfunction = hashfunction

    def calculate_hash(self, key: int) -> int | None:
        return self.hashfunction.hash(key, self.capacity)

    @abstractmethod
    def insert(self, key: int, value: Any):
        pass

    @abstractmethod
    def update(self, key: int, value: Any):
        pass

    @abstractmethod
    def remove(self, key: int):
        pass

    @abstractmethod
    def find(self, key: int):
        pass

    @abstractmethod
    def _find_entry(self, key: int):
        pass

    @abstractmethod
    def __str__(self):
        pass


class OpenAddressHashTable(HashTable):

    def __init__(self, size:int,
                 collisionsolver: HashCollisionSolver = LinearProbingCollisionSolver(), #dodaj podrazumevano
                 hashfunction: HashFunction = DivisionHashFunction(), #dodaj podrazumevano
                 ):
        super().__init__(size,hashfunction)
        self.collisionsolver = collisionsolver
        self.DELETED = object()

    def update(self, key: int, value: Any):
        entry = self._find_entry(key)
        if entry is None:
            raise KeyError(f"Key {key} not in hash table")
        self.values[entry] = value
        return entry

    def insert(self, key: int, value: Any):
        if key in self.keys:
            raise KeyError("Key already exists")
        if self.size == self.capacity:
            raise OverflowError("Table is full")
        entry = self.calculate_hash(key)
        if self.keys[entry] is not None and self.keys[entry] != self.DELETED:
            entry = self.collisionsolver.solve_collision(self.keys, key, entry)
        if entry is not None:
            self.keys[entry] = key
            self.values[entry] = value
            self.size += 1
            return entry
        return None

    def remove(self, key: int):
        entry = self._find_entry(key)
        if entry is None:
            return False
        self.keys[entry] = self.DELETED
        self.values[entry] = None
        self.size -= 1
        return True

    def _find_entry(self, key: int):
        entry = self.calculate_hash(key)
        if self.keys[entry] == key:
            return entry
        entry = self.collisionsolver.find(self.keys, key, entry)
        if self.keys[entry] is None:
            return None
        return entry

    def find(self, key: int):
        entry = self._find_entry(key)
        if entry is None: return None
        return self.values[entry]

    def __str__(self):
        pass


class SeparateChainingHashTable(HashTable):

    def __init__(self, size:int,
                 hashfunction: HashFunction = DivisionHashFunction()):
        super().__init__(size,hashfunction)

    def insert(self, key: int, value: Any):
        entry = self.calculate_hash(key)
        if self.keys[entry] is None:
            #napravi novu listu i za kljuc i za vrednost
            self.keys[entry] = None
        else:
            #ulancaj u listu i kljuc i vrednost
            self.keys[entry] = None

    def remove(self, key: int):
        entry = self.calculate_hash(key)
        if self.keys[entry] is None:
            return False
        #izbaci iz liste
        return True

    def _find_entry(self, key: int):
        pass

    def find(self, key: int):
        entry = self.calculate_hash(key)
        #u petlji nadji da li ga ima i vrati vrednost
        return None

    def update(self, key: int, value: Any):
        pass

    def __str__(self):
        pass


class MergedChainingHashTable(HashTable):
    def __init__(self, size:int,
                 hashfunction: HashFunction = DivisionHashFunction()):
        super().__init__(size,hashfunction)
        self.keys = [[None, None] for i in range (size)]
        self.values = [[None] for i in range (size)]
        self.free= 0

    def insert(self, key: int, value: Any):
        pass
        # if self.size == self.capacity:
        #     return None
        # entry = self.calculate_hash(key)
        # if self.keys[entry][0] is not None:
        #     last = self.keys[entry][1]
        #     while last is not None:
        #         last = self.keys[last][1]
        #     if last is not None:
        #         self.keys[last][1] = self.free
        #     entry = self.free
        # if entry is not None:
        #     if entry == self.free:
        #         while self.keys[self.free][0] is not None:
        #             self.free = (self.free + 1) % self.capacity
        #     self.keys[entry][0] = key
        #     self.size += 1
        #     return entry
        # return None

    def remove(self, key: Any):
        pass

    def update(self, key: int, value: Any):
        pass

    def _find_entry(self, key: int):
        pass

    def find(self, key: Any):
        pass

    def __str__(self):
        pass
