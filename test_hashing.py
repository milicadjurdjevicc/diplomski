import random
import unittest

import hash_table
from hash_function import (
    DivisionHashFunction, MultiplicativeHashFunction, MeanSquareHashFunction,
    ConstructionHashFunction, BaseConversionHashFunction,
)
from hash_collision_solver import (
    DELETED, LinearProbingCollisionSolver, QuadraticProbingCollisionSolver,
    RehashProbingSolver,
)


class RecordingHash(DivisionHashFunction):
    """Record the keys passed to the hash function."""

    def __init__(self) -> None:
        super().__init__(add_number=1, mul_number=2)
        self.calls = []

    def hash(self, key, hash_capacity):
        self.calls.append(key)
        return super().hash(key, hash_capacity)


class TestHashing(unittest.TestCase):
    """Tests for hash functions, collision solvers, and hash tables."""

    def test_rehashing_uses_current_indices(self) -> None:
        """Rehashing follows current indices and terminates when a cycle repeats."""
        secondary = RecordingHash()
        solver = RehashProbingSolver(secondary)
        # The sequence is 1 -> 3 -> 0 -> 1, independent of the inserted key.
        keys = [None, 10, None, 20, None, None, None]
        self.assertEqual(solver.solve_collision(keys, 99, 1), 0)
        self.assertEqual(secondary.calls, [1, 3])
        secondary.calls.clear()
        keys[0] = 99
        keys[3] = DELETED
        self.assertEqual(solver.find(keys, 99, 1), 0)
        self.assertEqual(secondary.calls, [1, 3])
        self.assertEqual(solver.solve_collision(keys, 100, 1), 3)
        keys[3] = 20
        self.assertIsNone(solver.solve_collision(keys, 100, 1))
        self.assertIsNone(solver.find(keys, 100, 1))
        # A fixed point must terminate without substituting a linear step.
        fixed = RehashProbingSolver(DivisionHashFunction())
        self.assertIsNone(fixed.solve_collision([10, None], 99, 0))
        secondary.calls.clear()
        self.assertEqual(solver.solve_collision([None] * 7, 99, 1), 1)
        self.assertEqual(secondary.calls, [])

    def test_hash_functions(self) -> None:
        """Hash functions produce the expected values for known inputs."""
        self.assertEqual(DivisionHashFunction(3, 2).hash(12, 11), 5)
        self.assertEqual(MultiplicativeHashFunction(0.5).hash(7, 10), 5)
        self.assertEqual(MultiplicativeHashFunction(0.75).hash(7, 10), 2)
        self.assertEqual(MultiplicativeHashFunction(0.75).hash(-7, 10), 7)
        self.assertEqual(MultiplicativeHashFunction(0.75).hash(4, 10), 0)
        self.assertEqual(MultiplicativeHashFunction(0.1).hash(10, 100), 0)
        self.assertEqual(MeanSquareHashFunction().hash(44, 100), 93)
        self.assertEqual(ConstructionHashFunction(2).hash(123456, 100), 2)
        self.assertEqual(BaseConversionHashFunction(10, 2).hash(123, 100), 11)

    def test_hash_functions_return_valid_indices(self) -> None:
        """Hash indices stay within capacity and invalid arguments raise."""
        functions = [DivisionHashFunction(), MultiplicativeHashFunction(0.618),
                     MeanSquareHashFunction(), ConstructionHashFunction(3),
                     BaseConversionHashFunction(16, 7)]
        for function in functions:
            for capacity in (1, 2, 10, 101):
                for key in (-10**100, -51, 0, 1, 10**100):
                    self.assertIn(function.hash(key, capacity), range(capacity))
            with self.assertRaises(ValueError):
                function.hash(1, 0)
            with self.assertRaises(TypeError):
                function.hash('key', 10)

    def test_hash_functions_reject_invalid_parameters(self) -> None:
        """Hash functions reject invalid constructor parameters."""
        with self.assertRaises(ValueError):
            MultiplicativeHashFunction(1)
        with self.assertRaises(ValueError):
            ConstructionHashFunction(0)
        with self.assertRaises(ValueError):
            BaseConversionHashFunction(1, 10)

    def test_probe_sequences(self) -> None:
        """Collision solvers handle empty, full, and deleted-slot probe sequences."""
        solvers = [LinearProbingCollisionSolver(), QuadraticProbingCollisionSolver(),
                   RehashProbingSolver(DivisionHashFunction(add_number=2)),
                   RehashProbingSolver(DivisionHashFunction(add_number=1))]
        for solver in solvers:
            self.assertIsNone(solver.find([], 1, 0))
            self.assertIsNone(solver.solve_collision([], 1, 0))
            self.assertIsNone(solver.find([0] * 7, 99, 0))
            self.assertIsNone(solver.solve_collision([0] * 7, 99, 0))
            self.assertEqual(solver.solve_collision([DELETED] * 7, 99, 0), 0)
        solver = LinearProbingCollisionSolver(2)
        self.assertIsNone(solver.solve_collision([1, None, 2, None], 3, 0))
        self.assertIsNone(RehashProbingSolver(DivisionHashFunction()).solve_collision([1, None], 2, 0))
        self.assertEqual(QuadraticProbingCollisionSolver().solve_collision([1, 2, None, None, None], 5, 0), 4)

    def test_table_operations_randomized(self) -> None:
        """Seeded table operations agree with a reference dictionary."""
        for capacity in (1, 8, 17):
            tables = [
                hash_table.SeparateChainingHashTable(capacity),
                hash_table.MergedChainingHashTable(capacity),
            ]
            for solver in (LinearProbingCollisionSolver(), LinearProbingCollisionSolver(2),
                           QuadraticProbingCollisionSolver(),
                           RehashProbingSolver(DivisionHashFunction(add_number=1))):
                tables.append(hash_table.OpenAddressHashTable(capacity, solver))
            for table in tables:
                reference = {}
                rng = random.Random(100)
                for _ in range(500):
                    key = rng.randrange(-20, 21)
                    operation = rng.choice(['insert', 'remove', 'update', 'find'])
                    value = rng.choice([None, 0, 'value', (1, 2)])
                    if operation == 'insert':
                        if key in reference:
                            with self.assertRaises(KeyError):
                                table.insert(key, value)
                        elif table.size == capacity and not isinstance(table, hash_table.SeparateChainingHashTable):
                            with self.assertRaises(OverflowError):
                                table.insert(key, value)
                        else:
                            entry = table.insert(key, value)
                            if entry is not None:
                                reference[key] = value
                    elif operation == 'remove':
                        entry = table.remove(key)
                        self.assertEqual(entry is not None, key in reference)
                        reference.pop(key, None)
                    elif operation == 'update':
                        if key in reference:
                            self.assertIsNotNone(table.update(key, value))
                            reference[key] = value
                        else:
                            with self.assertRaises(KeyError):
                                table.update(key, value)
                    else:
                        self.assertEqual(table.find(key), reference.get(key))
                    self.assertEqual(table.size, len(reference))
                    for stored, expected in reference.items():
                        self.assertIsNotNone(table._find_entry(stored))
                        self.assertEqual(table.find(stored), expected)
                self.assertIsInstance(str(table), str)

    def test_open_addressing_preserves_probe_chain_after_deletion(self) -> None:
        """Deleted slots preserve lookup paths and can be reused."""
        table = hash_table.OpenAddressHashTable(5)
        for key in (0, 5, 10):
            table.insert(key, key)
        table.remove(5)
        self.assertEqual(table.find(10), 10)
        with self.assertRaises(KeyError):
            table.insert(10, 'duplicate')
        self.assertEqual(table.insert(15, 15), 1)

    def test_merged_chaining_preserves_shared_roots_after_deletion(self) -> None:
        """Deleting a chained entry keeps the other entries reachable."""
        for removed in (0, 5, 1, 10):
            table = hash_table.MergedChainingHashTable(5)
            for key in (0, 5, 1, 10):
                table.insert(key, key)
            table.remove(removed)
            for key in {0, 5, 1, 10} - {removed}:
                self.assertEqual(table.find(key), key)

    def test_hash_tables_reject_invalid_capacity_and_keys(self) -> None:
        """Hash tables reject invalid capacities and None keys."""
        for cls in (hash_table.OpenAddressHashTable, hash_table.SeparateChainingHashTable,
                    hash_table.MergedChainingHashTable):
            with self.assertRaises(ValueError):
                cls(0)
            with self.assertRaises(TypeError):
                cls(3).insert(None, 'invalid')


if __name__ == "__main__":
    unittest.main()
