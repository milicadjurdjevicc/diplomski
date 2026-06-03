from abc import ABC, abstractmethod
from typing import Any

from hash_collision_solver import HashCollisionSolver
from hash_functions import HashFunction

class HashTable(ABC):

    def __init__(self, size:int,
                 hashfunction: HashFunction, #dodaj podrazumevano
                 ):
        self.table = [None] * size
        self.size = 0
        self.capacity = size
        self.hashfunction = hashfunction

    def calculate_hash(self, key: Any):
        return self.hashfunction.hash(key)

    @abstractmethod
    def insert(self, key: Any):
        pass

    @abstractmethod
    def remove(self, key: Any):
        pass

    @abstractmethod
    def find(self, key: Any):
        pass

    @abstractmethod
    def print_table(self):
        pass


class OpenAddressHashTable(HashTable):

    def __init__(self, size:int,
                 collisionsolver: HashCollisionSolver, #dodaj podrazumevano
                 hashfunction: HashFunction, #dodaj podrazumevano
                 ):
        super().__init__(size,hashfunction)
        self.collisionsolver = collisionsolver

    def insert(self, key: Any):
        if self.size == self.capacity:
            return None
        entry = self.calculate_hash(key)
        if self.table[entry] is not None:
            entry = self.collisionsolver.solve_collision(self.table, key, entry)
        if entry:
            self.table[entry] = key
            self.size += 1
            return entry
        return None

    def remove(self, key: Any):
        entry = self.find(key)
        if entry is None:
            return False
        self.table[entry] = None
        self.size -= 1
        return True

    def find(self, key: Any):
        entry = self.calculate_hash(key)
        if entry in self.table:
            entry = self.collisionsolver.solve_collision(self.table, key, entry)
        if self.table[entry] == key:
            return entry
        return None

    def print_table(self):
        pass


class SeparateChainingHashTable(HashTable):

    def __init__(self, size:int,
                 hashfunction: HashFunction ):
        super().__init__(size,hashfunction)

    def insert(self, key: Any):
        entry = self.calculate_hash(key)
        if self.table[entry] is None:
            #napravi novu listu
            self.table[entry] = None
        else:
            #ulancaj u listu
            self.table[entry] = None

    def remove(self, key: Any):
        entry = self.calculate_hash(key)
        if self.table[entry] is None:
            return False
        #izbaci iz liste
        return True

    def find(self, key: Any):
        entry = self.calculate_hash(key)
        #u petlji nadji da li ga ima
        return None

    def print_table(self):
        pass


class MergedChainingHashTable(HashTable):
    def __init__(self, size:int,
                 hashfunction: HashFunction):
        super().__init__(size,hashfunction)
        self.table = [[None, None]] * size
        self.free= 0

    def insert(self, key: Any):
        if self.size == self.capacity:
            return None
        entry = self.calculate_hash(key)
        if self.table[entry][0] is not None:
            last = self.table[entry][1]
            while last is not None:
                last = self.table[last][1]
            if last is not None:
                self.table[last][1] = self.free
            entry = self.free
        if entry:
            if entry == self.free:
                while self.table[free][0] is not None:
                    free = (free + 1) % self.capacity
            self.table[entry][0] = key
            self.size += 1
            return entry
        return None

    def print_table(self):
        pass
