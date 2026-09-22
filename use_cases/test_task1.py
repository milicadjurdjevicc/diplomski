import random
import unittest
from math import gcd

from algorithms.hash_function import DivisionHashFunction
from algorithms.hash_table import HashTable
from use_cases.task1 import (TwoChoiceHashTable, SecondaryHashFunction,
                             CountingDoubleHashingCollisionSolver)
from algorithms.hash_collision_solver import DELETED


class Task1Tests(unittest.TestCase):
    def test_collision_solver_counts_and_inherited_lookup(self):
        solver = CountingDoubleHashingCollisionSolver(
            DivisionHashFunction(add_number=1, mul_number=0))
        keys = [10, DELETED, 30, None, None]
        self.assertEqual(solver.solve_collision_with_count(keys, 40, 0), (1, 1))
        self.assertEqual(solver.solve_collision(keys, 40, 0), 1)
        self.assertEqual(solver.find(keys, 30, 0), 2)
        self.assertIsNone(solver.find(keys, 40, 0))
        self.assertEqual(solver.solve_collision_with_count([1, 2], 3, 0), (None, 2))
        self.assertEqual(solver.solve_collision_with_count([], 3, 0), (None, 0))

    def test_deleted_slots_preserve_both_paths_and_are_reused(self):
        table = TwoChoiceHashTable(7, DivisionHashFunction(add_number=0, mul_number=0),
                                   DivisionHashFunction(add_number=3, mul_number=0),
                                   DivisionHashFunction(add_number=1, mul_number=0))
        for key in (10, 20, 30, 40):
            table.insert(key, str(key))
        storage = table.keys
        self.assertEqual(table.remove(10), 0)
        self.assertEqual(table.remove(20), 3)
        self.assertIs(table.keys, storage)
        self.assertIs(table.keys[0], table.DELETED)
        self.assertIs(table.keys[3], table.DELETED)
        self.assertEqual(table._find_entry(30), 1)
        self.assertEqual(table._find_entry(40), 4)
        self.assertEqual(table.find(40), '40')
        for key in (30, 40):
            with self.assertRaises(KeyError):
                table.insert(key)
        self.assertEqual(table.insert(50, '50'), 0)
        self.assertEqual(table.insert(60, '60'), 3)
        self.assertEqual(table.size, 4)
        table.remove(50)
        table.rehash(11)
        self.assertFalse(any(key is table.DELETED for key in table.keys))
        for key in (30, 40, 60):
            self.assertEqual(table.find(key), str(key))

    def test_all_deleted_probe_cycle_terminates(self):
        table = TwoChoiceHashTable(3)
        for key in range(3):
            table.insert(key, key)
        for key in range(3):
            table.remove(key)
        self.assertTrue(all(key is table.DELETED for key in table.keys))
        self.assertIsNone(table.find(99))
        self.assertEqual(str(table), '{}')
        table.insert(99, 'reused')
        self.assertEqual(table.find(99), 'reused')

    def test_base_table_interface(self):
        table = TwoChoiceHashTable(7)
        self.assertIsInstance(table, HashTable)
        self.assertFalse(table.needs_rehash())
        for key in (0, 7, 14, 21):
            table.insert(key, str(key))
        self.assertTrue(table.needs_rehash())
        index = table._find_entry(14)
        self.assertEqual(table.update(14, None), index)
        self.assertIsNone(table.find(14))
        self.assertIsNotNone(table._find_entry(14))
        self.assertIsNotNone(table.remove(7))
        self.assertIsNone(table.find(7))
        self.assertIsNone(table.remove(99))
        table.rehash(13)
        for key in (0, 14, 21):
            self.assertIsNotNone(table._find_entry(key))
        self.assertEqual(table.find(21), '21')
        self.assertEqual(table.size, 3)
        self.assertFalse(table.needs_rehash())
        with self.assertRaises(KeyError):
            table.update(99, 'missing')
        with self.assertRaises(OverflowError):
            table.rehash(2)
        self.assertEqual(table.capacity, 13)
        self.assertIn('21', str(table))

    def test_collision_choice_and_tie(self):
        table = TwoChoiceHashTable(7, DivisionHashFunction(add_number=0, mul_number=0),
                          DivisionHashFunction(add_number=3, mul_number=0),
                          DivisionHashFunction(add_number=1, mul_number=0))
        for key, index in ((10, 0), (20, 3), (30, 1), (40, 4)):
            self.assertEqual(table.insert(key, str(key)), index)
        for key, index in ((10, 0), (20, 3), (30, 1), (40, 4)):
            self.assertEqual(table._find_entry(key), index)
            self.assertEqual(table.find(key), str(key))
        with self.assertRaises(KeyError):
            table.insert(20, 'duplicate')
        self.assertEqual(table.size, 4)
        self.assertEqual(table.find(20), '20')
        self.assertIsNone(table._find_entry(99))

    def test_full_tables_and_negative_keys(self):
        rng = random.Random(42)
        for capacity in (1, 2, 8, 17, 30):
            table = TwoChoiceHashTable(capacity)
            keys = rng.sample(range(-1000, 1000), capacity)
            for key in keys:
                table.insert(key, str(key))
                for stored in keys[:table.size]:
                    self.assertEqual(table.find(stored), str(stored))
            self.assertIsNone(table._find_entry(2000))
            with self.assertRaises(OverflowError):
                table.insert(2000)
            with self.assertRaises(KeyError):
                table.insert(keys[-1])

    def test_exhausted_paths(self):
        table = TwoChoiceHashTable(6, DivisionHashFunction(add_number=0, mul_number=0),
                          DivisionHashFunction(add_number=1, mul_number=0),
                          DivisionHashFunction(add_number=2, mul_number=0))
        for key in range(6):
            table.insert(key)
        self.assertEqual(table.size, 6)
        with self.assertRaises(OverflowError):
            table.insert(6)
        table = TwoChoiceHashTable(5, DivisionHashFunction(add_number=0, mul_number=0),
                          DivisionHashFunction(add_number=1, mul_number=0),
                          DivisionHashFunction(add_number=0, mul_number=0))
        self.assertEqual(table.insert(10), 0)
        self.assertEqual(table.insert(20), 1)
        # The existing double-hashing solver replaces a zero step with one.
        self.assertEqual(table.insert(30), 2)
        self.assertEqual(table._find_entry(30), 2)
        self.assertEqual(table._find_entry(20), 1)

    def test_hashes_and_validation(self):
        self.assertEqual(DivisionHashFunction(add_number=1, mul_number=3).hash(-2, 7), 2)
        for capacity in range(1, 31):
            for key in range(-30, 30):
                step = SecondaryHashFunction().hash(key, capacity)
                self.assertGreater(step, 0)
                self.assertEqual(gcd(step, capacity), 1)
        for capacity in (0, -1, 2.5):
            with self.assertRaises(ValueError):
                TwoChoiceHashTable(capacity)
        table = TwoChoiceHashTable(5)
        for operation in (table.insert, table.find):
            with self.assertRaises(TypeError):
                operation('key')


if __name__ == '__main__':
    unittest.main()
