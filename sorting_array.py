from typing import Any
from comparator import Comparator, DefaultComparator


def _before(a, b, reverse, comparator):
    """
    Check whether the first value precedes the second in the requested order.

    Args:
        a (Any): First value.
        b (Any): Second value.
        reverse (bool): Whether to reverse the comparator's result.
        comparator (Comparator): The ordering rule.

    Returns:
        bool: True if a belongs before b.
    """
    result = comparator.compare(a, b)
    return result < 0 if reverse else result > 0


def insertion_sort(arr: list[Any], reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Sort the list using insertion sort.

    Args:
        arr (list[Any]): The list to sort in place.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        list[Any]: The same list with its values sorted.
    """
    for i in range(1, len(arr)):
        value, j = arr[i], i
        while j > 0 and _before(value, arr[j - 1], reverse, comparator):
            arr[j] = arr[j - 1]
            j -= 1
        arr[j] = value
    return arr


def selection_sort(arr: list[Any], reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Sort the list using selection sort.

    Args:
        arr (list[Any]): The list to sort in place.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        list[Any]: The same list with its values sorted.
    """
    for i in range(len(arr) - 1):
        best = i
        for j in range(i + 1, len(arr)):
            if _before(arr[j], arr[best], reverse, comparator):
                best = j
        arr[i], arr[best] = arr[best], arr[i]
    return arr


def bubble_sort(arr: list[Any], reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Sort the list using bubble sort.

    Args:
        arr (list[Any]): The list to sort in place.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        list[Any]: The same list with its values sorted.
    """
    for end in range(len(arr) - 1, 0, -1):
        changed = False
        for i in range(end):
            if _before(arr[i + 1], arr[i], reverse, comparator):
                arr[i], arr[i + 1] = arr[i + 1], arr[i]
                changed = True
        if not changed:
            break
    return arr


def quick_sort(arr: list[Any], reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Sort the list using iterative three-way quicksort and an explicit stack.

    Process the smaller partition first to keep stack space O(log n).

    Args:
        arr (list[Any]): The list to sort in place.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        list[Any]: The same list with its values sorted.
    """
    stack = [(0, len(arr) - 1)]
    while stack:
        low, high = stack.pop()
        if low >= high:
            continue

        pivot = arr[(low + high) // 2]
        left, i, right = low, low, high
        while i <= right:
            if _before(arr[i], pivot, reverse, comparator):
                arr[left], arr[i] = arr[i], arr[left]
                left += 1
                i += 1
            elif _before(pivot, arr[i], reverse, comparator):
                arr[i], arr[right] = arr[right], arr[i]
                right -= 1
            else:
                i += 1

        if low < left - 1: stack.append((low, left - 1))
        if right + 1 < high: stack.append((right + 1, high))
    return arr


def quick_sort_r(arr: list[Any], low: int, high: int, reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Sort an inclusive range using three-way quicksort, recursing on both partitions.

    Args:
        arr (list[Any]): The list to sort in place.
        low (int): Inclusive starting index.
        high (int): Inclusive ending index.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        list[Any]: The same list with its values sorted.

    Raises:
        IndexError: If low is negative or high is outside the list.
    """
    if low < 0 or high >= len(arr):
        raise IndexError('Sort bounds are outside the list')
    if low >= high:
        return arr

    pivot = arr[(low + high) // 2]
    left, i, right = low, low, high
    while i <= right:
        if _before(arr[i], pivot, reverse, comparator):
            arr[left], arr[i] = arr[i], arr[left]
            left += 1
            i += 1
        elif _before(pivot, arr[i], reverse, comparator):
            arr[i], arr[right] = arr[right], arr[i]
            right -= 1
        else:
            i += 1

    quick_sort_r(arr, low, left - 1, reverse, comparator)
    quick_sort_r(arr, right + 1, high, reverse, comparator)
    return arr


def merge_sort(arr: list[Any], reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Sort the list using iterative, stable merge sort.

    Merge adjacent runs of length one, then two, four, and so on.

    Args:
        arr (list[Any]): The list to sort in place.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        list[Any]: The same list with its values sorted.
    """
    width = 1
    while width < len(arr):
        for low in range(0, len(arr), 2 * width):
            middle = min(low + width, len(arr))
            high = min(low + 2 * width, len(arr))
            left, right = arr[low:middle], arr[middle:high]
            i = j = 0
            result = []
            while i < len(left) and j < len(right):
                if _before(right[j], left[i], reverse, comparator):
                    result.append(right[j])
                    j += 1
                else:
                    result.append(left[i])
                    i += 1
            arr[low:high] = result + left[i:] + right[j:]
        width *= 2
    return arr


def merge_sort_r(arr: list[Any], low: int, high: int, reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Sort an inclusive range using stable merge sort, recursing on both halves.

    Args:
        arr (list[Any]): The list to sort in place.
        low (int): Inclusive starting index.
        high (int): Inclusive ending index.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        list[Any]: The same list with its values sorted.

    Raises:
        IndexError: If low is negative or high is outside the list.
    """
    if low < 0 or high >= len(arr):
        raise IndexError('Sort bounds are outside the list')
    if low >= high:
        return arr
    middle = (low + high) // 2
    merge_sort_r(arr, low, middle, reverse, comparator)
    merge_sort_r(arr, middle + 1, high, reverse, comparator)
    left, right = arr[low:middle + 1], arr[middle + 1:high + 1]
    i = j = 0
    result = []
    while i < len(left) and j < len(right):
        if _before(right[j], left[i], reverse, comparator):
            result.append(right[j])
            j += 1
        else:
            result.append(left[i])
            i += 1
    arr[low:high + 1] = result + left[i:] + right[j:]
    return arr


def shaker_sort(arr: list[Any], reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Sort the list using bidirectional bubble sort.

    Args:
        arr (list[Any]): The list to sort in place.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        list[Any]: The same list with its values sorted.
    """
    low, high = 0, len(arr) - 1
    while low < high:
        changed = False
        for i in range(low, high):
            if _before(arr[i + 1], arr[i], reverse, comparator):
                arr[i], arr[i + 1] = arr[i + 1], arr[i]
                changed = True
        high -= 1
        for i in range(high, low, -1):
            if _before(arr[i], arr[i - 1], reverse, comparator):
                arr[i], arr[i - 1] = arr[i - 1], arr[i]
                changed = True
        low += 1
        if not changed:
            break
    return arr


def _validate_integers(arr):
    """
    Validate the input for counting and radix sorts.

    Args:
        arr (list[Any]): Values to validate.

    Raises:
        TypeError: If any value is not an integer.
    """
    if any(not isinstance(value, int) for value in arr):
        raise TypeError('Counting and radix sorts require integers')


def radix_sort(arr: list[Any], reverse=False):
    """
    Sort the list using LSD radix sort.

    Process nonnegative integers by units, tens, hundreds, and higher digits.
    Negative values raise ValueError.

    Args:
        arr (list[Any]): The list to sort in place.
        reverse (bool): Whether to reverse the ordering. Defaults to False.

    Returns:
        list[Any]: The same list with its values sorted.

    Raises:
        TypeError: If any value is not an integer.
    """
    _validate_integers(arr)
    if not arr:
        return arr
    if any(value < 0 for value in arr):
        raise ValueError('Radix sort requires nonnegative integers')
    maximum = max(arr)
    place = 1
    while maximum // place:
        buckets = [[] for _ in range(10)]
        for value in arr:
            digit = (value // place) % 10
            buckets[digit].append(value)
        digits = range(9, -1, -1) if reverse else range(10)

        result = []
        for digit in digits:
            for value in buckets[digit]:
                result.append(value)
        arr[:] = result
        place *= 10
    return arr


def count_sort(arr: list[Any], reverse=False):
    """
    Sort the list using counting sort.

    Negative integers are supported. Extra space is proportional to the value range.

    Args:
        arr (list[Any]): The list to sort in place.
        reverse (bool): Whether to reverse the ordering. Defaults to False.

    Returns:
        list[Any]: The same list with its values sorted.

    Raises:
        TypeError: If any value is not an integer.
    """
    _validate_integers(arr)
    if not arr:
        return arr
    minimum, maximum = min(arr), max(arr)
    counts = [0] * (maximum - minimum + 1)
    for value in arr:
        counts[value - minimum] += 1
    offsets = range(len(counts) - 1, -1, -1) if reverse else range(len(counts))

    result = []
    for offset in offsets:
        for _ in range(counts[offset]):
            result.append(offset + minimum)
    arr[:] = result
    return arr


def shell_sort(arr: list[Any], inc: list[int], reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Sort the list using Shellsort.

    Args:
        arr (list[Any]): The list to sort in place.
        inc (list[int]): Positive gaps to apply; a final gap of one is added if needed.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        list[Any]: The same list with its values sorted.

    Raises:
        ValueError: If a gap is not a positive integer.
    """
    gaps = list(inc)
    if any(not isinstance(gap, int) or gap <= 0 for gap in gaps):
        raise ValueError('Shell-sort gaps must be positive integers')
    if not gaps or gaps[-1] != 1:
        gaps.append(1)
    for gap in gaps:
        for i in range(gap, len(arr)):
            value, j = arr[i], i
            while j >= gap and _before(value, arr[j - gap], reverse, comparator):
                arr[j] = arr[j - gap]
                j -= gap
            arr[j] = value
    return arr

def _adjust(arr:list[Any], index: int, len: int, reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Restore heap order by sifting the value at index down in place.

    Assume the child subtrees already satisfy heap order. Keep the value that
    belongs later in the requested sort order above its children.

    Args:
        arr (list[Any]): The list containing the heap.
        index (int): Starting index within the heap; must satisfy 0 <= index < len.
        len (int): Number of elements in the active heap, excluding the sorted suffix.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        None: The heap is adjusted in place.
    """
    value = arr[index]
    child = 2*index + 1
    while child < len:
        if child<len-1 and _before(arr[child], arr[child+1], reverse, comparator):
            child += 1
        if not _before(value, arr[child], reverse, comparator):
            break
        else:
            arr[index] = arr[child]
            index = child
            child = 2*index + 1
    arr[index] = value
    return

def heap_sort(arr, reverse=False, comparator: Comparator = DefaultComparator()):
    """
    Sort the list using heap sort.

    Args:
        arr (list[Any]): The list to sort in place.
        reverse (bool): Whether to reverse the ordering. Defaults to False.
        comparator (Comparator): Ordering rule; positive means the first value comes before the second.

    Returns:
        list[Any]: The same list with its values sorted.
    """

    for i in range(len(arr)//2 - 1, -1, -1):
        _adjust(arr, i, len(arr), reverse, comparator)
    for i in range(len(arr)-1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        _adjust(arr, 0, i, reverse, comparator)
    return arr
