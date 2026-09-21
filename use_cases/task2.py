#Naći četvrti najmanji element datog niza 9, 3, 75, 85, 14, 84, 75, 11, 20, 54
# primenom zadatih algoritama sortiranja. Napisati koliko koraka algoritma je
# potrebno za dobijanje rezultata

from typing import Any

from algorithms.sorting_array import QuickSort, SelectionSort


def find_element(arr: list[Any], index: int) -> dict[str, tuple[Any, int]]:
    """Return each sort's (element, steps) for a zero-based sorted index.

    Run QuickSort and SelectionSort on separate copies of arr. Results are
    keyed by 'QuickSort' and 'SelectionSort'.
    Duplicates occupy separate positions. A step is one partition for
    quicksort or one minimum-selection pass for selection sort, rather than
    an individual comparison or swap. Stop once the target is finalized.
    Quicksort retains its normal partition order, including partitions that
    do not contain the target; this is not quickselect.
    """
    if not isinstance(index, int):
        raise TypeError('Index must be an integer')
    if not 0 <= index < len(arr):
        raise IndexError('Index must be within the array')
    quicksort = QuickSort(arr.copy())
    while len(arr) > 1 and not quicksort.stack.is_empty():
        quicksort.step()
        left, right = quicksort.pivot_range
        low, high = quicksort.partition_range
        if left <= index <= right:
            break
        # A one-element outer partition needs no further sorting.
        if index == low == left - 1 or index == high == right + 1:
            break

    selection_sort = SelectionSort(arr.copy())
    # The final element is fixed after the preceding n - 1 passes.
    for _ in range(min(index + 1, len(arr) - 1)):
        selection_sort.step()

    return {
        'QuickSort': (quicksort.arr[index], quicksort.iteration),
        'SelectionSort': (selection_sort.arr[index], selection_sort.iteration),
    }


if __name__ == '__main__':
    cases = [
        ('Requested array', [9, 3, 75, 85, 14, 84, 75, 11, 20, 54], [0, 3, 6, 9]),
        ('Ascending', list(range(1, 11)), [0, 3, 9]),
        ('Descending', list(range(10, 0, -1)), [0, 3, 9]),
        ('Duplicates', [4, 2, 4, 1, 4, 2, 4, 1], [0, 3, 5]),
        ('Negative values', [-5, 12, 0, -9, 7, -2], [0, 2, 5]),
        ('All equal', [7] * 6, [3]),
        ('Singleton', [42], [0]),
    ]
    for label, arr, indices in cases:
        print(f'{label}: {arr}')
        for index in indices:
            for algorithm, (value, steps) in find_element(arr, index).items():
                print(f'  index={index}, {algorithm}: value={value}, steps={steps}')

