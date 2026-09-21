import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from algorithms.hash_table import OpenAddressHashTable
from use_cases.task3 import insert_with_rehash


class Task3Tests(unittest.TestCase):
    def test_given_arguments(self):
        keys = [4, 15, 19, 7, 11, 5, 8, 25]
        original = keys.copy()
        output = StringIO()
        with redirect_stdout(output):
            table = insert_with_rehash(keys, 10, 0.7, 15)
        self.assertEqual(output.getvalue(), '')
        self.assertEqual(keys, original)
        self.assertIsInstance(table, OpenAddressHashTable)
        self.assertEqual(table.capacity, 15)
        self.assertEqual(table.size, 8)
        self.assertEqual(table.keys,
                         [15, None, None, None, 4, 5, 19, 7, 8, None, 25, 11, None, None, None])
        for key in keys:
            self.assertEqual(table.find(key), key)
        self.assertIsNone(table.find(99))

    def test_rehash_occurs_at_threshold_before_next_insertion(self):
        events = []
        original_rehash = OpenAddressHashTable.rehash

        def record_rehash(table, new_capacity):
            events.append((table.size, table.capacity, new_capacity, table.keys.copy()))
            original_rehash(table, new_capacity)

        with patch.object(OpenAddressHashTable, 'rehash', record_rehash):
            insert_with_rehash([4, 15, 19, 7, 11, 5, 8, 25], 10, 0.7, 15)
        self.assertEqual(len(events), 1)
        size, capacity, new_capacity, keys = events[0]
        self.assertEqual((size, capacity, new_capacity), (7, 10, 15))
        self.assertIn(8, keys)
        self.assertNotIn(25, keys)

    def test_below_threshold_and_collision_wraparound(self):
        table = insert_with_rehash([4, 9, -1], 5, 0.8, 10)
        self.assertEqual(table.capacity, 5)
        self.assertEqual(table.keys, [9, -1, None, None, 4])
        for key in (4, 9, -1):
            self.assertEqual(table.find(key), key)

    def test_empty_input(self):
        table = insert_with_rehash([], 10, 0.7, 15)
        self.assertEqual(table.size, 0)
        self.assertEqual(table.capacity, 10)
        self.assertEqual(table.keys, [None] * 10)

    def test_duplicate_keys_rejected(self):
        with self.assertRaises(KeyError):
            insert_with_rehash([4, 4], 10, 0.7, 15)

    def test_invalid_parameters(self):
        for capacity in (0, -1, 1.5):
            with self.subTest(capacity=capacity), self.assertRaises(ValueError):
                insert_with_rehash([], capacity, 0.7, 15)
            with self.subTest(new_capacity=capacity), self.assertRaises(ValueError):
                insert_with_rehash([], 10, 0.7, capacity)
        for threshold in (0, -0.1, 1.1):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                insert_with_rehash([], 10, threshold, 15)
        with self.assertRaises(TypeError):
            insert_with_rehash(['4'], 10, 0.7, 15)

    def test_rehash_capacity_too_small(self):
        with self.assertRaises(OverflowError):
            insert_with_rehash([1, 2, 3], 4, 0.75, 2)


if __name__ == '__main__':
    unittest.main()
