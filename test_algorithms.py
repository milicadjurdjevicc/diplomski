import random
import unittest
from functools import cmp_to_key

import hash_table
import sorting_array as arrays
from comparator import Comparator
from linked_list import LinkedList
from hash_function import (
    DivisionHashFunction, MultiplicativeHashFunction, MeanSquareHashFunction,
    ConstructionHashFunction, BaseConversionHashFunction,
)
from hash_collision_solver import (
    DELETED, LinearProbingCollisionSolver, QuadraticProbingCollisionSolver,
    RehashProbingSolver,
)


class AbsoluteComparator(Comparator):
    def compare(self, a, b):
        return (abs(a) < abs(b)) - (abs(a) > abs(b))


ARRAY_SORTS = [arrays.insertion_sort, arrays.selection_sort, arrays.bubble_sort,
               arrays.quick_sort, arrays.merge_sort, arrays.shaker_sort,
               arrays.radix_sort, arrays.count_sort, arrays.shell_sort, arrays.heap_sort]


class SortingTests(unittest.TestCase):
    def test_radix_nonnegative_integers(self):
        for source in ([], [0], [0, 0], [170, 45, 75, 90, 802, 24, 2, 66, 0, 45]):
            for reverse in (False, True):
                data = source.copy()
                self.assertIs(arrays.radix_sort(data, reverse), data)
                self.assertEqual(data, sorted(source, reverse=reverse))
        data = [5, -1, 3]
        with self.assertRaises(ValueError):
            arrays.radix_sort(data)
        self.assertEqual(data, [5, -1, 3])

    def test_array_sorts(self):
        rng = random.Random(40)
        cases = [[], [1], [5] * 20, list(range(30)), list(range(30, -1, -1))]
        cases += [[rng.randrange(-50, 51) for _ in range(n)] for n in range(60)]
        for sort in ARRAY_SORTS:
            for reverse in (False, True):
                for source in cases:
                    if sort is arrays.radix_sort:
                        source = [abs(value) for value in source]
                    with self.subTest(sort=sort.__name__, reverse=reverse, source=source):
                        data = source.copy()
                        kwargs = {'inc': [7, 3]} if sort is arrays.shell_sort else {}
                        self.assertIs(sort(data, reverse=reverse, **kwargs), data)
                        self.assertEqual(data, sorted(source, reverse=reverse))

    def test_comparators(self):
        comparator = AbsoluteComparator()
        source = [-8, 2, -4, 1, -3, 7]
        for reverse in (False, True):
            expected = sorted(source, key=cmp_to_key(lambda a, b: -comparator.compare(a, b)), reverse=reverse)
            for sort in ARRAY_SORTS:
                if sort in (arrays.radix_sort, arrays.count_sort):
                    continue
                data = source.copy()
                kwargs = {'inc': [4]} if sort is arrays.shell_sort else {}
                sort(data, reverse=reverse, comparator=comparator, **kwargs)
                self.assertEqual(data, expected, sort.__name__)

    def test_stability_and_subranges(self):
        for sort in (arrays.insertion_sort, arrays.bubble_sort, arrays.merge_sort, arrays.shaker_sort):
            for reverse in (False, True):
                data = [-2, 2, -1, 1, -2, 2]
                expected = sorted(data, key=abs, reverse=reverse)
                sort(data, reverse=reverse, comparator=AbsoluteComparator())
                self.assertEqual(data, expected)
        for sort in (arrays.quick_sort_r, arrays.merge_sort_r):
            data = [99, 3, 1, 2, -99]
            self.assertIs(sort(data, 1, 3), data)
            self.assertEqual(data, [99, 1, 2, 3, -99])
        data = list(range(4000))
        arrays.quick_sort(data)
        self.assertEqual(data, list(range(4000)))

    def test_validation(self):
        for sort in (arrays.radix_sort, arrays.count_sort):
            with self.assertRaises(TypeError):
                sort([1, 2.5])
        with self.assertRaises(ValueError):
            arrays.shell_sort([2, 1], [0])


class HashTests(unittest.TestCase):
    def test_rehashing_uses_current_indices(self):
        class RecordingHash(DivisionHashFunction):
            def __init__(self):
                super().__init__(add_number=1, mul_number=2)
                self.calls = []

            def hash(self, key, hash_capacity):
                self.calls.append(key)
                return super().hash(key, hash_capacity)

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

    def test_hash_functions(self):
        self.assertEqual(DivisionHashFunction(3, 2).hash(12, 11), 5)
        self.assertEqual(MultiplicativeHashFunction(0.5).hash(7, 10), 5)
        self.assertEqual(MultiplicativeHashFunction(0.75).hash(7, 10), 2)
        self.assertEqual(MultiplicativeHashFunction(0.75).hash(-7, 10), 7)
        self.assertEqual(MultiplicativeHashFunction(0.75).hash(4, 10), 0)
        self.assertEqual(MultiplicativeHashFunction(0.1).hash(10, 100), 0)
        self.assertEqual(MeanSquareHashFunction().hash(44, 100), 93)
        self.assertEqual(ConstructionHashFunction(2).hash(123456, 100), 2)
        self.assertEqual(BaseConversionHashFunction(10, 2).hash(123, 100), 11)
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
        for create in (lambda: MultiplicativeHashFunction(1), lambda: ConstructionHashFunction(0),
                       lambda: BaseConversionHashFunction(1, 10)):
            with self.assertRaises(ValueError):
                create()

    def test_probe_sequences(self):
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

    def test_table_operations_randomized(self):
        factories = [hash_table.SeparateChainingHashTable, hash_table.MergedChainingHashTable]
        for solver in (LinearProbingCollisionSolver(), LinearProbingCollisionSolver(2),
                       QuadraticProbingCollisionSolver(),
                       RehashProbingSolver(DivisionHashFunction(add_number=1))):
            factories.append(lambda size, solver=solver: hash_table.OpenAddressHashTable(size, solver))
        for factory in factories:
            for capacity in (1, 8, 17):
                table, reference = factory(capacity), {}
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

    def test_tombstones_and_shared_roots(self):
        table = hash_table.OpenAddressHashTable(5)
        for key in (0, 5, 10):
            table.insert(key, key)
        table.remove(5)
        self.assertEqual(table.find(10), 10)
        with self.assertRaises(KeyError):
            table.insert(10, 'duplicate')
        self.assertEqual(table.insert(15, 15), 1)
        for removed in (0, 5, 1, 10):
            table = hash_table.MergedChainingHashTable(5)
            for key in (0, 5, 1, 10):
                table.insert(key, key)
            table.remove(removed)
            for key in {0, 5, 1, 10} - {removed}:
                self.assertEqual(table.find(key), key)
        self.assertIs(hash_table.OpenAddressHashTable, hash_table.OpenAddressHashTable)
        for cls in (hash_table.OpenAddressHashTable, hash_table.SeparateChainingHashTable,
                    hash_table.MergedChainingHashTable):
            with self.assertRaises(ValueError):
                cls(0)
            with self.assertRaises(TypeError):
                cls(3).insert(None, 'invalid')


if __name__ == '__main__':
    unittest.main()
