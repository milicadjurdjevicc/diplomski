#Napisati iterativnu implementaciju sledećeg algoritma heširanja.
# Za heširanje se koriste dve heš funkcije, h1(K) i h2(K),
# dok se za razrešavanje kolizija koristi sekundarna heš funkcija g(k).
# Nad ključem K koji se ubacuje u tabelu se primenjuju i funkcija h1(K) i
# h2(K), a kao ulaz se koristi rezultat funkcije za koju se dobije manje kolizija.
# U slučaju jednakog broja kolizija, koristi se funkcija h1(K).
# Potrebno je realizovati operacije umetanja i pretrage

from math import gcd
from typing import Any

from algorithms.hash_collision_solver import DELETED, DoubleHashingCollisionSolver
from algorithms.hash_function import HashFunction, DivisionHashFunction
from algorithms.hash_table import OpenAddressHashTable


class SecondaryHashFunction(HashFunction):
    """Produce a positive probe step coprime to the table capacity."""

    def hash(self, key: int, capacity: int) -> int:
        if capacity == 1:
            return 1
        step = 1 + key % (capacity - 1)
        while gcd(step, capacity) != 1:
            step += 1
        return step


class CountingDoubleHashingCollisionSolver(DoubleHashingCollisionSolver):
    """Reuse double hashing and report collisions before an available slot."""

    def solve_collision_with_count(self, keys, key: int,
                                   entry: int) -> tuple[int | None, int]:
        collisions = 0
        for index in self._indices(key, entry, len(keys)):
            if keys[index] is None or keys[index] is DELETED:
                return index, collisions
            collisions += 1
        return None, collisions


class TwoChoiceHashTable(OpenAddressHashTable):
    """Iterative open addressing with two starting hashes and one probe step.

    Each path visits (h(key) + i * g(key)) % capacity. Insertion chooses the
    path with fewer occupied slots before its first empty slot; ties favor
    h1. Search checks both paths. Strategies must remain deterministic and
    unchanged while in use. Keys are unique integers. The parent provides
    storage, find, update, removal using DELETED markers, rehashing, and display.
    """

    def __init__(self, capacity: int, h1: HashFunction | None = None,
                 h2: HashFunction | None = None, g: HashFunction | None = None,
                 rehash_threshold: float = 0.5):
        solver = CountingDoubleHashingCollisionSolver(
            SecondaryHashFunction() if g is None else g
        )
        super().__init__(capacity, collisionsolver=solver, hashfunction=h1,
                         rehash_threshold=rehash_threshold)
        self.h2 = DivisionHashFunction(add_number=1, mul_number=3) if h2 is None else h2

    def _hashes(self, key: int) -> tuple[int, int]:
        start1 = self.calculate_hash(key)
        start2 = self.h2.hash(key, self.capacity)
        if not isinstance(start2, int) or not 0 <= start2 < self.capacity:
            raise ValueError('Second hash function returned an invalid slot')
        return start1, start2

    def insert(self, key: int, value: Any = None) -> int:
        """Insert a key and optional value, returning its index.

        Raise KeyError for duplicates or OverflowError if both paths are
        exhausted. Custom steps can leave some empty slots unreachable.
        """
        # Search both complete paths before reusing a deleted slot: an existing
        # copy of the key may be farther along either path.
        if self._find_entry(key) is not None:
            raise KeyError(f'Key {key} already in hash table')
        if self.size == self.capacity:
            raise OverflowError('Table is full')
        start1, start2 = self._hashes(key)
        index1, collisions1 = self.collisionsolver.solve_collision_with_count(self.keys, key, start1)
        index2, collisions2 = self.collisionsolver.solve_collision_with_count(self.keys, key, start2)
        if index1 is None and index2 is None:
            raise OverflowError('Neither probe path has an empty slot')
        if index2 is None or (index1 is not None and collisions1 <= collisions2):
            index = index1
        else:
            index = index2
        self.keys[index] = key
        self.values[index] = value
        self.size += 1
        return index

    def _find_entry(self, key: int) -> int | None:
        """Return the key's index, or None if it is absent."""
        start1, start2 = self._hashes(key)
        for start in (start1, start2):
            index = self.collisionsolver.find(self.keys, key, start)
            if index is not None:
                return index
        return None

    def search(self, key: int) -> int | None:
        """Return the key's index, or None if it is absent."""
        return self._find_entry(key)
