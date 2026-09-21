import random
import unittest

from algorithms.hash_table import (OpenAddressHashTable, SeparateChainingHashTable, MergedChainingHashTable)
from algorithms.hash_function import (
    DivisionHashFunction, MultiplicativeHashFunction, MeanSquareHashFunction,
    ConstructionHashFunction, BaseConversionHashFunction,
)
from algorithms.hash_collision_solver import (
    DELETED, LinearProbingCollisionSolver, QuadraticProbingCollisionSolver,
    RehashProbingSolver, DoubleHashingCollisionSolver,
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

    def test_double_hashing_uses_original_key(self) -> None:
        """The secondary hash is evaluated once per search on the original key."""
        secondary = RecordingHash()
        solver = DoubleHashingCollisionSolver(secondary)
        # h2(4) = 2 modulo 7; probe from 1 through 3 to 5.
        keys = [None, 10, None, 20, None, None, None]
        self.assertEqual(solver.solve_collision(keys, 4, 1), 5)
        self.assertEqual(secondary.calls, [4])
        secondary.calls.clear()
        keys[3], keys[5] = DELETED, 4
        self.assertEqual(solver.find(keys, 4, 1), 5)
        self.assertEqual(secondary.calls, [4])
        self.assertEqual(solver.solve_collision(keys, 4, 1), 3)
        secondary.calls.clear()
        self.assertEqual(solver.solve_collision([None] * 7, 4, 1), 1)
        self.assertEqual(secondary.calls, [4])

    def test_double_hashing_returns_probe_list(self) -> None:
        """Probe indices are returned as a complete list, including short cycles."""
        solver = DoubleHashingCollisionSolver(DivisionHashFunction())
        self.assertEqual(solver._indices(2, 1, 7), [1, 3, 5, 0, 2, 4, 6])
        self.assertEqual(solver._indices(2, 0, 4), [0, 2])
        self.assertEqual(solver._indices(0, 0, 3), [0, 1, 2])
        self.assertEqual(solver._indices(2, 0, 1), [0])
        self.assertEqual(solver._indices(2, 0, 0), [])

    def test_double_hashing_zero_step_and_cycles(self) -> None:
        """Zero steps make progress; non-coprime steps terminate at their cycle."""
        solver = DoubleHashingCollisionSolver(DivisionHashFunction())
        self.assertEqual(solver.solve_collision([10, None, None], 3, 0), 1)
        self.assertIsNone(solver.solve_collision([10, None, 20, None], 2, 0))
        self.assertIsNone(solver.find([10, None, 20, None], 2, 0))
        self.assertIsNone(solver.solve_collision([], 1, 0))
        self.assertIsNone(solver.find([], 1, 0))
        self.assertEqual(solver.solve_collision([None], 1, 0), 0)
        self.assertIsNone(solver.solve_collision([10], 1, 0))
        self.assertEqual(solver.find([10], 10, 0), 0)

    def test_double_hashing_rejects_invalid_secondary_hash(self) -> None:
        """An invalid secondary index raises before indexing the slot array."""
        class InvalidHash(DivisionHashFunction):
            def hash(self, key, hash_capacity):
                return invalid

        for invalid in (-1, 5, 1.5, None):
            with self.subTest(result=invalid):
                solver = DoubleHashingCollisionSolver(InvalidHash())
                with self.assertRaises(ValueError):
                    solver.solve_collision([10] * 5, 1, 0)

    def test_double_hashing_table_rehash_and_deletion(self) -> None:
        """Colliding keys remain reachable through deletion, reuse, and resize."""
        solver = DoubleHashingCollisionSolver(DivisionHashFunction(add_number=2))
        table = OpenAddressHashTable(7, collisionsolver=solver)
        for key in (0, 7, 14, 21):
            table.insert(key, str(key))
        table.remove(7)
        self.assertEqual(table.find(21), '21')
        self.assertEqual(table.insert(28, '28'), 2)
        table.rehash(11)
        for key in (0, 14, 21, 28):
            self.assertEqual(table.find(key), str(key))
        self.assertIsNone(table.find(7))

    def test_default_hash_functions_are_independent(self) -> None:
        """Changing one default strategy cannot affect another table's lookups."""
        for cls in (OpenAddressHashTable, SeparateChainingHashTable, MergedChainingHashTable):
            with self.subTest(table=cls.__name__):
                first, second = cls(5), cls(5)
                second.insert(0, 'zero')
                self.assertIsNot(first.hashfunction, second.hashfunction)
                first.hashfunction.add_number = 1
                self.assertEqual(second.find(0), 'zero')
                self.assertEqual(cls(5).hashfunction.add_number, 0)

    def test_default_collision_solvers_are_independent(self) -> None:
        """Changing another table's probe increment cannot hide colliding keys."""
        first, second = OpenAddressHashTable(5), OpenAddressHashTable(5)
        for key in (0, 5):
            second.insert(key, str(key))
        self.assertIsNot(first.collisionsolver, second.collisionsolver)
        first.collisionsolver.step = 2
        self.assertEqual(second.find(5), '5')
        self.assertEqual(OpenAddressHashTable(5).collisionsolver.step, 1)

    def test_explicit_strategies_are_retained(self) -> None:
        """User-provided strategies keep their identity and configured behavior."""
        function = DivisionHashFunction(add_number=2)
        for cls in (OpenAddressHashTable, SeparateChainingHashTable, MergedChainingHashTable):
            table = cls(5, hashfunction=function)
            self.assertIs(table.hashfunction, function)
            self.assertEqual(table.insert(0, 'zero'), 2)
        solver = LinearProbingCollisionSolver(2)
        table = OpenAddressHashTable(5, collisionsolver=solver, hashfunction=None)
        self.assertIs(table.collisionsolver, solver)
        self.assertEqual(table.insert(0, 'zero'), 0)
        self.assertEqual(table.insert(5, 'five'), 2)

    def test_rehashing_uses_current_indices(self) -> None:
        """Rehashing follows current indices and terminates when a cycle repeats."""
        secondary = RecordingHash()
        solver = RehashProbingSolver(secondary)
        # The sequence is 1 -> 3 -> 0 -> 1, independent of the inserted key.
        keys = [None, 10, None, 20, None, None, None]
        self.assertEqual(solver.solve_collision(keys, 99, 1), 0)
        self.assertEqual(secondary.calls, [1, 3, 0])
        secondary.calls.clear()
        keys[0] = 99
        keys[3] = DELETED
        self.assertEqual(solver.find(keys, 99, 1), 0)
        self.assertEqual(secondary.calls, [1, 3, 0])
        self.assertEqual(solver.solve_collision(keys, 100, 1), 3)
        keys[3] = 20
        self.assertIsNone(solver.solve_collision(keys, 100, 1))
        self.assertIsNone(solver.find(keys, 100, 1))
        # A fixed point must terminate without substituting a linear step.
        fixed = RehashProbingSolver(DivisionHashFunction())
        self.assertIsNone(fixed.solve_collision([10, None], 99, 0))
        secondary.calls.clear()
        self.assertEqual(solver.solve_collision([None] * 7, 99, 1), 1)
        self.assertEqual(secondary.calls, [1, 3, 0])

    def test_rehashing_returns_probe_list(self) -> None:
        """Return complete probe lists, stopping before the first repeated index."""
        solver = RehashProbingSolver(RecordingHash())
        self.assertEqual(solver._indices(99, 1, 7), [1, 3, 0])
        self.assertEqual(solver._indices(99, 0, 0), [])
        self.assertEqual(solver._indices(99, 0, 1), [0])
        fixed = RehashProbingSolver(DivisionHashFunction())
        self.assertEqual(fixed._indices(99, 2, 7), [2])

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
                SeparateChainingHashTable(capacity),
                MergedChainingHashTable(capacity),
            ]
            for solver in (LinearProbingCollisionSolver(), LinearProbingCollisionSolver(2),
                           QuadraticProbingCollisionSolver(),
                           DoubleHashingCollisionSolver(DivisionHashFunction(add_number=2)),
                           RehashProbingSolver(DivisionHashFunction(add_number=1))):
                tables.append(OpenAddressHashTable(capacity, solver))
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
                        elif table.size == capacity and not isinstance(table, SeparateChainingHashTable):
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
        table = OpenAddressHashTable(5)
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
            table = MergedChainingHashTable(5)
            for key in (0, 5, 1, 10):
                table.insert(key, key)
            table.remove(removed)
            for key in {0, 5, 1, 10} - {removed}:
                self.assertEqual(table.find(key), key)

    def test_merged_chaining_tracks_free_slot(self) -> None:
        """The free slot remains accurate across filling, deletion, and reuse."""
        for capacity in (1, 5):
            table = MergedChainingHashTable(capacity)
            for key in range(capacity):
                self.assertEqual(table.free, key)
                table.insert(key * capacity, key)
            self.assertIsNone(table.free)
            with self.assertRaises(OverflowError):
                table.insert(-1, 'full')
            self.assertIsNone(table.free)
            table.remove(0)
            self.assertIsNotNone(table.free)
            self.assertIsNone(table.keys[table.free][0])
            table.insert(-1, 'reused')
            self.assertIsNone(table.free)
            self.assertEqual(table.find(-1), 'reused')
            for key in range(1, capacity):
                self.assertEqual(table.find(key * capacity), key)

    def test_rehash_threshold_validation(self) -> None:
        """Each concrete table exposes and validates the load-factor threshold."""
        for cls in (OpenAddressHashTable, SeparateChainingHashTable, MergedChainingHashTable):
            for threshold in (0, -1, float('inf'), float('nan'), None, 'half'):
                with self.assertRaises(ValueError):
                    cls(3, rehash_threshold=threshold)
            self.assertEqual(cls(3, rehash_threshold=1).rehash_threshold, 1)
        for cls in (OpenAddressHashTable, MergedChainingHashTable):
            with self.assertRaises(ValueError):
                cls(3, rehash_threshold=2)
        table = SeparateChainingHashTable(1, rehash_threshold=0.5)
        self.assertFalse(table.needs_rehash())
        table.insert(0, 'first')
        table.insert(1, 'second')
        self.assertTrue(table.needs_rehash())

    def test_separate_chaining_rehash_threshold_counts_entries(self) -> None:
        """Colliding entries count separately and thresholds may exceed one."""
        table = SeparateChainingHashTable(2, rehash_threshold=1.5)
        self.assertEqual(table.rehash_threshold, 1.5)
        self.assertFalse(table.needs_rehash())
        for key in (0, 2):
            table.insert(key, None)
        self.assertFalse(table.needs_rehash())
        table.insert(4, None)
        self.assertTrue(table.needs_rehash())
        table.remove(0)
        self.assertFalse(table.needs_rehash())
        table.insert(6, None)
        self.assertTrue(table.needs_rehash())
        table.rehash(4)
        self.assertFalse(table.needs_rehash())

    def test_table_rehash_preserves_entries(self) -> None:
        """Growth, same-size rebuilds, and shrinking retain live entries."""
        for cls in (OpenAddressHashTable, SeparateChainingHashTable, MergedChainingHashTable):
            table = cls(5)
            value = []
            for key, stored in ((0, None), (5, 'removed'), (1, value), (10, 'ten')):
                table.insert(key, stored)
            table.remove(5)
            for capacity in (11, 11, 3):
                table.rehash(capacity)
                self.assertEqual(table.capacity, capacity)
                self.assertEqual(table.size, 3)
                self.assertIsNotNone(table._find_entry(0))
                self.assertIsNone(table.find(0))
                self.assertIs(table.find(1), value)
                self.assertEqual(table.find(10), 'ten')
                self.assertIsNone(table._find_entry(5))
                if isinstance(table, MergedChainingHashTable):
                    if capacity == 3:
                        self.assertIsNone(table.free)
                    else:
                        self.assertIsNone(table.keys[table.free][0])
            table.remove(1)
            table.insert(7, 'seven')
            self.assertEqual(table.find(7), 'seven')
            empty = cls(5)
            empty.rehash(1)
            self.assertEqual(empty.size, 0)
            empty.insert(0, 'first')
            self.assertEqual(empty.find(0), 'first')

    def test_separate_chaining_rehash_to_one_bucket(self) -> None:
        """Bucket count may be smaller than entry count after shrinking."""
        table = SeparateChainingHashTable(5)
        for key in range(8):
            table.insert(key, str(key))
        table.rehash(1)
        self.assertEqual(table.capacity, 1)
        self.assertEqual(table.size, 8)
        for key in range(8):
            self.assertEqual(table.find(key), str(key))

    def test_rehash_rejects_invalid_capacity_without_changes(self) -> None:
        """Invalid or insufficient capacity does not destroy stored entries."""
        for cls in (OpenAddressHashTable, SeparateChainingHashTable, MergedChainingHashTable):
            table = cls(3)
            table.insert(0, 'zero')
            table.insert(3, 'three')
            for capacity in (0, -1, 2.5, None, '5'):
                with self.assertRaises(ValueError):
                    table.rehash(capacity)
            if cls is not SeparateChainingHashTable:
                with self.assertRaises(OverflowError):
                    table.rehash(1)
            self.assertEqual(table.capacity, 3)
            self.assertEqual(table.size, 2)
            self.assertEqual(table.find(0), 'zero')
            self.assertEqual(table.find(3), 'three')

    def test_rehash_restores_table_after_hash_failure(self) -> None:
        """A hash failing partway through a rebuild leaves the table usable."""
        class InvalidOnResize(DivisionHashFunction):
            def hash(self, key, hash_capacity):
                if hash_capacity == 7 and key == 1:
                    return hash_capacity
                return super().hash(key, hash_capacity)

        for cls in (OpenAddressHashTable, SeparateChainingHashTable, MergedChainingHashTable):
            table = cls(3, hashfunction=InvalidOnResize())
            table.insert(0, 'zero')
            table.insert(1, 'one')
            keys, values = table.keys, table.values
            with self.assertRaises(ValueError):
                table.rehash(7)
            self.assertIs(table.keys, keys)
            self.assertIs(table.values, values)
            self.assertEqual(table.capacity, 3)
            self.assertEqual(table.size, 2)
            self.assertEqual(table.find(0), 'zero')
            self.assertEqual(table.find(1), 'one')
            table.insert(2, 'two')
            self.assertEqual(table.find(2), 'two')

    def test_rehash_restores_table_after_probe_exhaustion(self) -> None:
        """A new capacity may prevent probing from reaching enough slots."""
        table = OpenAddressHashTable(3, LinearProbingCollisionSolver(2))
        for key in (0, 4, 8):
            table.insert(key, str(key))
        with self.assertRaises(OverflowError):
            table.rehash(4)
        self.assertEqual(table.capacity, 3)
        self.assertEqual(table.size, 3)
        for key in (0, 4, 8):
            self.assertEqual(table.find(key), str(key))

    def test_hash_tables_reject_invalid_capacity_and_keys(self) -> None:
        """Hash tables reject invalid capacities and None keys."""
        for cls in (OpenAddressHashTable, SeparateChainingHashTable, MergedChainingHashTable):
            with self.assertRaises(ValueError):
                cls(0)
            with self.assertRaises(TypeError):
                cls(3).insert(None, 'invalid')


if __name__ == "__main__":
    unittest.main()
