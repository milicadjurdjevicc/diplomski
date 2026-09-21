import random
import unittest

from algorithms.sorting_array import QuickSort
from use_cases.task2 import find_element


class Task2Tests(unittest.TestCase):
    def test_pivot_ranges(self):
        for arr in ([3, 1, 3, 2, 3, 4], [7] * 5, [2, 1], [5]):
            sorter = QuickSort(arr.copy())
            expected = sorted(arr)
            self.assertIsNone(sorter.pivot_range)
            while not sorter.stack.is_empty():
                sorter.step()
                if sorter.pivot_range is not None:
                    left, right = sorter.pivot_range
                    low, high = sorter.partition_range
                    self.assertTrue(low <= left <= right <= high)
                    self.assertEqual(sorter.arr[left:right + 1], expected[left:right + 1])
                    self.assertTrue(all(value == sorter.arr[left]
                                        for value in sorter.arr[left:right + 1]))
            sorter.arr.clear()
            sorter.sort()
            self.assertIsNone(sorter.pivot_range)
            self.assertIsNone(sorter.partition_range)

    def test_requested_array(self):
        arr = [9, 3, 75, 85, 14, 84, 75, 11, 20, 54]
        self.assertEqual(find_element(arr, 3),
                         {'QuickSort': (14, 1), 'SelectionSort': (14, 4)})

    def test_all_indices(self):
        rng = random.Random(42)
        arrays = [[1], [2, 1], [7] * 5, list(range(10)), list(range(9, -1, -1))]
        arrays += [[rng.randrange(-10, 11) for _ in range(rng.randrange(1, 25))]
                   for _ in range(50)]
        for arr in arrays:
            original = arr.copy()
            for index, expected in enumerate(sorted(arr)):
                results = find_element(arr, index)
                self.assertEqual(set(results), {'QuickSort', 'SelectionSort'})
                for value, steps in results.values():
                    self.assertEqual(value, expected)
                    self.assertGreaterEqual(steps, 0)
                    self.assertLessEqual(steps, len(arr) - 1)
                    self.assertEqual(arr, original)

    def test_early_stop(self):
        self.assertEqual(find_element([5], 0),
                         {'QuickSort': (5, 0), 'SelectionSort': (5, 0)})
        self.assertEqual(find_element([2] * 10, 4)['QuickSort'], (2, 1))
        self.assertEqual(find_element([3, 2, 1], 0)['SelectionSort'], (1, 1))

    def test_invalid_arguments(self):
        for arr, index in (([], 0), ([1], -1), ([1], 1)):
            with self.assertRaises(IndexError):
                find_element(arr, index)
        with self.assertRaises(TypeError):
            find_element([1], 0.5)


if __name__ == '__main__':
    unittest.main()
