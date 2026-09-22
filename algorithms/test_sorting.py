import random
import unittest

import algorithms.sorting_array as arrays
from algorithms.comparator import Comparator


class AbsoluteComparator(Comparator):
    """Compare values by their absolute magnitude."""

    def compare(self, a, b, reverse: bool = False) -> bool:
        """Return whether a precedes b by magnitude in the requested order."""
        return abs(a) > abs(b) if reverse else abs(a) < abs(b)


ARRAY_SORTS = [arrays.InsertionSort, arrays.SelectionSort, arrays.BubbleSort,
               arrays.QuickSort, arrays.QuickSortRecursive, arrays.MergeSort,
               arrays.MergeSortRecursive, arrays.ShakerSort, arrays.RadixSort,
               arrays.CountSort, arrays.ShellSort, arrays.HeapSort]


class TestSorting(unittest.TestCase):
    """Tests for sorting instances and their in-place sort() API."""

    def test_quicksorts_process_smaller_partition_first(self) -> None:
        """Both variants visit the smaller side first in either ordering."""
        class RecordingQuickSort(arrays.QuickSortRecursive):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.visited = []

            def sort(self):
                self.visited.append((self.low, self.high))
                return super().sort()

        for pivot in (2, 5):
            for reverse in (False, True):
                # First, middle, and last values select the chosen median.
                source = [0, *[value for value in range(1, 7) if value != pivot], 7]
                source.insert(3, pivot)
                expected_range = (0, 1) if (pivot == 2) != reverse else (6, 7)
                with self.subTest(pivot=pivot, reverse=reverse):
                    iterative = arrays.QuickSort(source.copy(), reverse=reverse)
                    iterative.step()
                    self.assertEqual(iterative.stack.peek(), expected_range)
                    self.assertEqual(iterative.sort(), sorted(source, reverse=reverse))

                    recursive = RecordingQuickSort(source.copy(), reverse=reverse)
                    self.assertEqual(recursive.sort(), sorted(source, reverse=reverse))
                    self.assertEqual(recursive.visited[1], expected_range)
                    self.assertEqual((recursive.low, recursive.high), (0, 7))

    def test_sorting_bases_require_step_implementation(self) -> None:
        """Base classes and incomplete subclasses cannot silently skip sorting."""
        class IncompleteSort(arrays.Sorting):
            pass

        for cls in (arrays.Sorting, IncompleteSort):
            with self.subTest(sort=cls.__name__):
                with self.assertRaises(TypeError):
                    cls([2, 1])

    def test_sorters_restart_on_changed_values(self) -> None:
        """Reusing an instance resets progress and honors its current ordering."""
        for cls in ARRAY_SORTS:
            kwargs = {'inc': [2, 1]} if cls is arrays.ShellSort else {}
            data = [4, 1, 3, 2]
            sorter = cls(data, **kwargs)
            sorter.sort()
            for reverse in (True, False):
                with self.subTest(sort=cls.__name__, reverse=reverse):
                    data[:] = [2, 4, 1, 3]
                    sorter.reverse = reverse
                    self.assertIs(sorter.sort(), data)
                    self.assertEqual(data, sorted([2, 4, 1, 3], reverse=reverse))

    def test_iterative_sorters_restart_after_resize(self) -> None:
        """Restarting uses the current length, even after an empty input."""
        for cls in ARRAY_SORTS:
            if cls in (arrays.QuickSortRecursive, arrays.MergeSortRecursive):
                continue  # Recursive sorts retain explicitly configured bounds.
            kwargs = {'inc': [2, 1]} if cls is arrays.ShellSort else {}
            data = [2, 1]
            sorter = cls(data, **kwargs)
            for source in ([3, 1, 4, 2], [], [2, 1]):
                with self.subTest(sort=cls.__name__, source=source):
                    data[:] = source
                    self.assertIs(sorter.sort(), data)
                    self.assertEqual(data, sorted(source))

    def test_steps_manage_their_own_progress(self) -> None:
        """Repeated steps match sort(), with no manual state changes required."""
        for cls in ARRAY_SORTS:
            if cls in (arrays.QuickSortRecursive, arrays.MergeSortRecursive, arrays.CountSort):
                continue
            kwargs = {'inc': [2, 1]} if cls is arrays.ShellSort else {}
            for reverse in (False, True):
                for source in ([], [1], [2, 1, 4, 3], [21, 3, 12, 0, 21]):
                    with self.subTest(sort=cls.__name__, reverse=reverse, source=source):
                        sorter = cls(source.copy(), reverse=reverse, **kwargs)
                        reference = cls(source.copy(), reverse=reverse, **kwargs)
                        reference.sort()
                        for _ in range(reference.iteration):
                            previous = sorter.iteration
                            sorter.step()
                            self.assertEqual(sorter.iteration, previous + 1)
                        self.assertEqual(sorter.arr, reference.arr)
                        for _ in range(2):
                            sorter.step()
                        self.assertEqual(sorter.iteration, reference.iteration)
                        self.assertEqual(sorter.arr, reference.arr)

    def test_sort_restarts_after_partial_steps(self) -> None:
        """sort() resets stale state after partial work and input changes."""
        for cls in ARRAY_SORTS:
            kwargs = {'inc': [2, 1]} if cls is arrays.ShellSort else {}
            data = [4, 1, 3, 2]
            sorter = cls(data, **kwargs)
            sorter.step()
            data[:] = [2, 4, 1, 3]
            reference = cls(data.copy(), **kwargs)
            with self.subTest(sort=cls.__name__):
                self.assertIs(sorter.sort(), data)
                self.assertEqual(data, reference.sort())
                self.assertEqual(sorter.iteration, reference.iteration)

    def test_radix_nonnegative_integers(self) -> None:
        """Radix sort orders nonnegative values in both directions."""
        for source in ([], [0], [0, 0], [170, 45, 75, 90, 802, 24, 2, 66, 0, 45]):
            for reverse in (False, True):
                data = source.copy()
                self.assertIs(arrays.RadixSort(data, reverse=reverse).sort(), data)
                self.assertEqual(data, sorted(source, reverse=reverse))

    def test_radix_strings(self) -> None:
        """Strings support prefixes, Unicode, reverse order, steps, and restarts."""
        for reverse in (False, True):
            data = []
            sorter = arrays.RadixSort(data, reverse=reverse)
            for source in (['banana', 'app', '', 'apple', 'app', 'a', '\0', 'č', '😀'],
                           ['', ''], ['z', 'aa'],
                           [chr(code) for code in (0x10ffff, 0xffff, 0x10000, 255, 256, 0)], []):
                with self.subTest(reverse=reverse, source=source):
                    data[:] = source
                    self.assertIs(sorter.sort(), data)
                    self.assertEqual(data, sorted(source, reverse=reverse))
                    stepped = arrays.RadixSort(source.copy(), reverse=reverse)
                    for _ in range(max(map(len, source), default=0) + 2):
                        stepped.step()
                    self.assertEqual(stepped.arr, data)
                    self.assertEqual(stepped.iteration, sorter.iteration)

    def test_radix_rejects_mixed_types(self) -> None:
        """Integer and string values cannot be mixed in one input."""
        for source in ([1, 'a'], ['a', 1]):
            with self.assertRaises(TypeError):
                arrays.RadixSort(source)

    def test_radix_rejects_negative_integers(self) -> None:
        """Negative values raise without changing the input."""
        data = [5, -1, 3]
        with self.assertRaises(ValueError):
            arrays.RadixSort(data)
        self.assertEqual(data, [5, -1, 3])

    def test_array_sorts(self) -> None:
        """All array sorts handle edge cases and seeded random inputs in place."""
        rng = random.Random(40)
        cases = [[], [1], [5] * 20, list(range(30)), list(range(30, -1, -1))]
        cases += [[rng.randrange(-50, 51) for _ in range(n)] for n in range(60)]
        for sort in ARRAY_SORTS:
            for reverse in (False, True):
                for source in cases:
                    if sort is arrays.RadixSort:
                        source = [abs(value) for value in source]
                    with self.subTest(sort=sort.__name__, reverse=reverse, source=source):
                        data = source.copy()
                        kwargs = {'inc': [7, 3]} if sort is arrays.ShellSort else {}
                        sorter = sort(data, reverse=reverse, **kwargs)
                        self.assertIs(sorter.sort(), data)
                        self.assertEqual(data, sorted(source, reverse=reverse))

    def test_comparators(self) -> None:
        """Comparison sorts respect a custom ordering in both directions."""
        comparator = AbsoluteComparator()
        source = [-8, 2, -4, 1, -3, 7]
        for reverse in (False, True):
            expected = sorted(source, key=abs, reverse=reverse)
            for sort in ARRAY_SORTS:
                if sort in (arrays.RadixSort, arrays.CountSort):
                    continue
                data = source.copy()
                kwargs = {'inc': [4]} if sort is arrays.ShellSort else {}
                sort(data, reverse=reverse, comparator=comparator, **kwargs).sort()
                self.assertEqual(data, expected, sort.__name__)

    def test_stable_sorts_preserve_equal_value_order(self) -> None:
        """Stable sorts keep the original order of equally ranked values."""
        for sort in (arrays.InsertionSort, arrays.BubbleSort, arrays.MergeSort,
                     arrays.MergeSortRecursive, arrays.ShakerSort):
            for reverse in (False, True):
                data = [-2, 2, -1, 1, -2, 2]
                expected = sorted(data, key=abs, reverse=reverse)
                sort(data, reverse=reverse, comparator=AbsoluteComparator()).sort()
                self.assertEqual(data, expected)

    def test_recursive_sorts_respect_subrange(self) -> None:
        """Recursive sorts change only the requested inclusive range."""
        for sort in (arrays.QuickSortRecursive, arrays.MergeSortRecursive):
            for reverse in (False, True):
                data = [99, 3, 1, 2, -99]
                sorter = sort(data, reverse=reverse)
                sorter.low, sorter.high = 1, 3
                self.assertIs(sorter.sort(), data)
                self.assertEqual(data, [99, *sorted([3, 1, 2], reverse=reverse), -99])
                self.assertEqual((sorter.low, sorter.high), (1, 3))

    def test_quick_sort_handles_large_sorted_input(self) -> None:
        """Iterative quicksort handles a large already sorted list."""
        data = list(range(4000))
        arrays.QuickSort(data).sort()
        self.assertEqual(data, list(range(4000)))

    def test_integer_sorts_reject_nonintegers(self) -> None:
        """Counting and radix sorts reject noninteger values."""
        for sort in (arrays.RadixSort, arrays.CountSort):
            with self.assertRaises(TypeError):
                sort([1, 2.5])

    def test_shell_sort_rejects_nonpositive_gap(self) -> None:
        """Shellsort rejects a zero gap."""
        with self.assertRaises(ValueError):
            arrays.ShellSort([2, 1], [0])

    def test_insertion_steps(self) -> None:
        """Each insertion step grows the sorted prefix by one value."""
        data = [3, 2, 1]
        sorter = arrays.InsertionSort(data)
        sorter.step()
        self.assertEqual(data, [2, 3, 1])
        sorter.step()
        self.assertEqual(data, [1, 2, 3])

    def test_shaker_steps_alternate_direction(self) -> None:
        """Forward and backward passes each shrink their own bound."""
        sorter = arrays.ShakerSort([4, 3, 2, 1])
        sorter.step()
        self.assertEqual(sorter.arr, [3, 2, 1, 4])
        self.assertFalse(sorter.direction)
        sorter.step()
        self.assertEqual(sorter.arr, [1, 3, 2, 4])
        self.assertTrue(sorter.direction)
        self.assertEqual((sorter.low, sorter.high), (1, 2))

    def test_shell_sort_can_restart(self) -> None:
        """sort() starts at the first gap when called again."""
        data = [3, 1, 2]
        sorter = arrays.ShellSort(data, [2])
        sorter.sort()
        data[:] = [2, 3, 1]
        self.assertIs(sorter.sort(), data)
        self.assertEqual(data, [1, 2, 3])

    def test_recursive_sorts_reject_invalid_bounds(self) -> None:
        """Recursive classes validate their public inclusive bounds."""
        for sort in (arrays.QuickSortRecursive, arrays.MergeSortRecursive):
            for low, high in ((-1, 1), (0, 2)):
                sorter = sort([2, 1])
                sorter.low, sorter.high = low, high
                with self.assertRaises(IndexError):
                    sorter.sort()


if __name__ == "__main__":
    unittest.main()
