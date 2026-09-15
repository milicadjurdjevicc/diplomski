import random
import unittest

import sorting_array as arrays
from comparator import Comparator


class AbsoluteComparator(Comparator):
    """Compare values by their absolute magnitude."""

    def compare(self, a, b) -> int:
        """Return a positive value when a has the smaller magnitude."""
        return (abs(a) < abs(b)) - (abs(a) > abs(b))


ARRAY_SORTS = [arrays.insertion_sort, arrays.selection_sort, arrays.bubble_sort,
               arrays.quick_sort, arrays.merge_sort, arrays.shaker_sort,
               arrays.radix_sort, arrays.count_sort, arrays.shell_sort, arrays.heap_sort]


class TestSorting(unittest.TestCase):
    """Tests for array sorting algorithms."""

    def test_radix_nonnegative_integers(self) -> None:
        """Radix sort orders nonnegative values in both directions."""
        for source in ([], [0], [0, 0], [170, 45, 75, 90, 802, 24, 2, 66, 0, 45]):
            for reverse in (False, True):
                data = source.copy()
                self.assertIs(arrays.radix_sort(data, reverse), data)
                self.assertEqual(data, sorted(source, reverse=reverse))

    def test_radix_rejects_negative_integers(self) -> None:
        """Negative values raise without changing the input."""
        data = [5, -1, 3]
        with self.assertRaises(ValueError):
            arrays.radix_sort(data)
        self.assertEqual(data, [5, -1, 3])

    def test_array_sorts(self) -> None:
        """All array sorts handle edge cases and seeded random inputs in place."""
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

    def test_comparators(self) -> None:
        """Comparison sorts respect a custom ordering in both directions."""
        comparator = AbsoluteComparator()
        source = [-8, 2, -4, 1, -3, 7]
        for reverse in (False, True):
            expected = sorted(source, key=abs, reverse=reverse)
            for sort in ARRAY_SORTS:
                if sort in (arrays.radix_sort, arrays.count_sort):
                    continue
                data = source.copy()
                kwargs = {'inc': [4]} if sort is arrays.shell_sort else {}
                sort(data, reverse=reverse, comparator=comparator, **kwargs)
                self.assertEqual(data, expected, sort.__name__)

    def test_stable_sorts_preserve_equal_value_order(self) -> None:
        """Stable sorts keep the original order of equally ranked values."""
        for sort in (arrays.insertion_sort, arrays.bubble_sort, arrays.merge_sort, arrays.shaker_sort):
            for reverse in (False, True):
                data = [-2, 2, -1, 1, -2, 2]
                expected = sorted(data, key=abs, reverse=reverse)
                sort(data, reverse=reverse, comparator=AbsoluteComparator())
                self.assertEqual(data, expected)

    def test_recursive_sorts_respect_subrange(self) -> None:
        """Recursive sorts change only the requested inclusive range."""
        for sort in (arrays.quick_sort_r, arrays.merge_sort_r):
            data = [99, 3, 1, 2, -99]
            self.assertIs(sort(data, 1, 3), data)
            self.assertEqual(data, [99, 1, 2, 3, -99])

    def test_quick_sort_handles_large_sorted_input(self) -> None:
        """Iterative quicksort handles a large already sorted list."""
        data = list(range(4000))
        arrays.quick_sort(data)
        self.assertEqual(data, list(range(4000)))

    def test_integer_sorts_reject_nonintegers(self) -> None:
        """Counting and radix sorts reject noninteger values."""
        for sort in (arrays.radix_sort, arrays.count_sort):
            with self.assertRaises(TypeError):
                sort([1, 2.5])

    def test_shell_sort_rejects_nonpositive_gap(self) -> None:
        """Shellsort rejects a zero gap."""
        with self.assertRaises(ValueError):
            arrays.shell_sort([2, 1], [0])


if __name__ == "__main__":
    unittest.main()

