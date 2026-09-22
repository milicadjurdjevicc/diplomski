from abc import ABC, abstractmethod
from typing import Any
from algorithms.comparator import Comparator, DefaultComparator
from data_structures.stack import Stack

class Sorting(ABC):
    """
    An abstract base for sorting a list in place with configurable ordering.

    Subclasses define the work performed by step(). Call sort() to manage the
    algorithm state and complete the sort. Recursive sorts and CountSort do
    not support incremental steps. Every supported step advances its own state;
    callers do not change iteration. Once complete, further steps do nothing.
    sort() restarts the algorithm on the current list. Recursive sorts restart
    within their configured inclusive low/high bounds.

    Attributes:
        arr (list[Any]): The input list, retained by reference and modified in place.
        comparator (Comparator): Ordering rule; compare(a, b, reverse) returns
            True when a precedes b and False for equal ordering.
        reverse (bool): Whether to reverse the comparator's ordering.
        iteration (int): Number of completed incremental steps since the last restart.
    """

    def __init__(self, arr: list[Any],  comparator: Comparator = DefaultComparator(), reverse: bool = False):
        """
        Store the input list and ordering settings without copying the list.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.
        """
        self.arr = arr
        self.comparator = comparator
        self.reverse = reverse
        self.iteration = 0

    def sort(self):
        """
        Run len(arr) - 1 steps and return the same list, sorted in place.

        Returns:
            list[Any]: The same list with the requested range sorted in place.
        """
        self.iteration = 0
        for i in range(1, len(self.arr)):
            self.step()
        return self.arr

    @abstractmethod
    def step(self):
        """
        Perform one algorithm-specific step; subclasses supply the operation.

        Returns:
            None: The sorting state and list are updated in place.
        """

class InsertionSort(Sorting):
    """
    A stable insertion sort that grows a sorted prefix one value at a time.
    """

    def __init__(self, arr: list[Any], comparator: Comparator = DefaultComparator(), reverse: bool = False):
        """
        Initialize the list and ordering settings described by Sorting.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.
        """
        super().__init__(arr, comparator, reverse)

    def step(self,):
        """
        Insert the value at iteration + 1 into the sorted prefix.

        Returns:
            None: The sorting state and list are updated in place.
        """
        if self.iteration >= len(self.arr) - 1:
            return
        value, j = self.arr[self.iteration + 1], self.iteration + 1
        while j > 0 and self.comparator.compare(value, self.arr[j - 1], self.reverse):
            self.arr[j] = self.arr[j - 1]
            j -= 1
        self.arr[j] = value
        self.iteration += 1

class SelectionSort(Sorting):
    """
    A selection sort that places the next value at the start of the unsorted suffix.

    Swapping the selected value into position can change the order of ties.
    """

    def __init__(self, arr: list[Any], comparator: Comparator = DefaultComparator(), reverse: bool = False   ):
        """
        Initialize the list and ordering settings described by Sorting.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.
        """
        super().__init__(arr, comparator, reverse)

    def step(self):
        """
        Select the earliest-ranked value in the unsorted suffix.

        Swap it into position iteration, then advance iteration by one.

        Returns:
            None: The sorting state and list are updated in place.
        """
        if self.iteration >= len(self.arr) - 1:
            return
        best = self.iteration
        for j in range(self.iteration + 1, len(self.arr)):
            if self.comparator.compare(self.arr[j], self.arr[best], self.reverse):
                best = j
        self.arr[self.iteration], self.arr[best] = self.arr[best], self.arr[self.iteration]
        self.iteration += 1

class ShellSort(Sorting):
    """
    A Shellsort implementation using gapped insertion passes.

    Equal-ranked values need not retain their original order.

    Attributes:
        gaps (list[int]): Positive gaps applied in order, ending with one.
    """

    def __init__(self, arr: list[Any], inc: list[int], comparator: Comparator = DefaultComparator(), reverse: bool = False):
        """
        Initialize sorting state and validate a copy of the gap sequence.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            inc (list[int]): Positive gaps used in order. A copy is stored, with a
                final gap of one appended when missing.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.

        Raises:
            ValueError: If a gap is not a positive integer.
        """
        super().__init__(arr, comparator, reverse)
        self.gaps = list(inc)
        if any(not isinstance(gap, int) or gap <= 0 for gap in self.gaps):
            raise ValueError('Shell-sort gaps must be positive integers')
        if not self.gaps or self.gaps[-1] != 1:
            self.gaps.append(1)


    def sort(self):
        """
        Apply all gap passes and return the same list, sorted in place.

        Returns:
            list[Any]: The same list with the requested range sorted in place.
        """
        self.iteration = 0
        for i in range(len(self.gaps)):
            self.step()
        return self.arr

    def step(self):
        """
        Apply the next gap and advance iteration to the following pass.

        Returns:
            None: The sorting state and list are updated in place.
        """
        if self.iteration >= len(self.gaps):
            return
        gap = self.gaps[self.iteration]
        for i in range(gap, len(self.arr)):
            value, j = self.arr[i], i
            while j >= gap and self.comparator.compare(value, self.arr[j - gap], self.reverse):
                self.arr[j] = self.arr[j - gap]
                j -= gap
            self.arr[j] = value
        self.iteration += 1

class BubbleSort(Sorting):
    """
    A stable bubble sort with early termination after a pass without swaps.

    Attributes:
        changed (bool): Whether the most recent pass swapped any values.
    """

    def __init__(self, arr: list[Any], comparator: Comparator = DefaultComparator(), reverse: bool = False   ):
        """
        Initialize sorting state and the changed flag for each pass.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.
        """
        super().__init__(arr, comparator, reverse)
        self.changed = False

    def step(self):
        """
        Move the latest-ranked value to the suffix and record any swaps.

        Returns:
            None: The sorting state and list are updated in place.
        """
        if self.iteration >= len(self.arr) - 1 or (self.iteration > 0 and not self.changed):
            return
        self.changed = False
        for i in range(len(self.arr)-1-self.iteration):
            if self.comparator.compare(self.arr[i + 1], self.arr[i], self.reverse):
                self.arr[i], self.arr[i + 1] = self.arr[i + 1], self.arr[i]
                self.changed = True
        self.iteration += 1

    def sort(self):
        """
        Run passes until sorted and return the original list.

        Returns:
            list[Any]: The same list with the requested range sorted in place.
        """
        self.iteration = 0
        self.changed = False
        for i in range(1, len(self.arr)):
            self.step()
            if not self.changed: break
        return self.arr

class ShakerSort(Sorting):
    """
    A stable bidirectional bubble sort over a shrinking range.

    Attributes:
        changed (bool): Whether the most recent pass swapped any values.
        low (int): Inclusive lower bound of the unsorted range.
        high (int): Inclusive upper bound of the unsorted range.
        direction (bool): True for a forward pass, False for a backward pass.
    """

    def __init__(self, arr: list[Any], comparator: Comparator = DefaultComparator(), reverse: bool = False   ):
        """
        Initialize bounds and start with a forward pass.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.
        """
        super().__init__(arr, comparator, reverse)
        self.changed = False
        self.low, self.high = 0, len(arr)-1
        self.direction = True

    def sort(self):
        """
        Alternate passes until sorted and return the original list.

        Returns:
            list[Any]: The same list with the requested range sorted in place.
        """
        self.iteration = 0
        self.direction = True
        self.changed = False
        self.low = 0
        self.high = len(self.arr)-1
        while self.low < self.high:
            self.step()
            if not self.changed:
                break
        return self.arr

    def step(self):
        """
        Perform one directional pass, shrink its bound, and switch direction.

        Returns:
            None: The sorting state and list are updated in place.
        """
        if self.low >= self.high or (self.iteration > 0 and not self.changed):
            return
        self.changed = False
        self.iteration += 1
        if self.direction:
            for i in range(self.low, self.high):
                if self.comparator.compare(self.arr[i + 1], self.arr[i], self.reverse):
                    self.arr[i], self.arr[i + 1] = self.arr[i + 1], self.arr[i]
                    self.changed = True
            self.high -= 1
            self.direction = False
            return
        for i in range(self.high, self.low, -1):
            if self.comparator.compare(self.arr[i], self.arr[i - 1], self.reverse):
                self.arr[i], self.arr[i - 1] = self.arr[i - 1], self.arr[i]
                self.changed = True
        self.low += 1
        self.direction = True

class QuickSort(Sorting):
    """
    An iterative three-way quicksort using an explicit stack.

    Pivots use the comparator median of the first, last, and middle values.
    Equal-ranked values are grouped together; their order is not preserved.

    Attributes:
        stack (Stack): Pending inclusive ranges to partition.
        pivot_range (tuple[int, int] | None): Inclusive finalized pivot block
            from the last iterative partition; None before partitioning.
        partition_range (tuple[int, int] | None): Inclusive input range of
            that partition. Singleton outer ranges are also finalized.
    """

    def __init__(self, arr: list[Any], comparator: Comparator = DefaultComparator(), reverse: bool = False   ):
        """
        Initialize the pending range stack with the entire list.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.
        """
        super().__init__(arr, comparator, reverse)
        self.stack = Stack()
        self.stack.push((0, len(arr)-1))
        self.pivot_range: tuple[int, int] | None = None
        self.partition_range: tuple[int, int] | None = None

    def _median_of_three(self, a, b, c):
        """
        Find the median of three values using the configured comparator.

        The reverse flag is passed to every comparison. The input values are
        returned directly without swaps or native ordering comparisons.

        Args:
            a (Any): First candidate value.
            b (Any): Second candidate value.
            c (Any): Third candidate value.

        Returns:
            Any: One of the three candidates with the middle comparator rank.
        """
        if self.comparator.compare(a, b, self.reverse):
            if self.comparator.compare(b, c, self.reverse):
                return b
            if self.comparator.compare(a, c, self.reverse):
                return c
            return a
        if self.comparator.compare(a, c, self.reverse):
            return a
        if self.comparator.compare(b, c, self.reverse):
            return c
        return b

    def step(self):
        """
        Partition one pending range and push its nontrivial outer partitions.

        Push the larger partition first so the smaller one is processed next.
        Trivial ranges are skipped; an empty stack means sorting is complete.

        Returns:
            None: The sorting state and list are updated in place.
        """
        if self.stack.is_empty():
            return
        low, high = self.stack.pop()
        while low >= high:
            if self.stack.is_empty(): return
            low, high = self.stack.pop()

        pivot = self._median_of_three(self.arr[low], self.arr[high], self.arr[(low + high) // 2])
        left, i, right = low, low, high
        while i <= right:
            if self.comparator.compare(self.arr[i], pivot, self.reverse):
                self.arr[left], self.arr[i] = self.arr[i], self.arr[left]
                left += 1
                i += 1
            elif self.comparator.compare(pivot, self.arr[i], self.reverse):
                self.arr[i], self.arr[right] = self.arr[right], self.arr[i]
                right -= 1
            else:
                i += 1

        self.pivot_range = (left, right)
        self.partition_range = (low, high)
        if left - low <= high - right:
            if right + 1 < high: self.stack.push((right + 1, high))
            if low < left - 1: self.stack.push((low, left - 1))
        else:
            if low < left - 1: self.stack.push((low, left - 1))
            if right + 1 < high: self.stack.push((right + 1, high))
        self.iteration += 1

    def sort(self):
        """
        Restart partitioning over the current list and return it sorted in place.

        Returns:
            list[Any]: The same list with the requested range sorted in place.
        """
        self.iteration = 0
        self.stack = Stack()
        self.stack.push((0, len(self.arr) - 1))
        self.pivot_range = None
        self.partition_range = None
        while not self.stack.is_empty():
            self.step()
        return self.arr

class QuickSortRecursive(QuickSort):
    """
    A recursive three-way quicksort using comparator-based median pivots.

    Recurse into the smaller partition before the larger partition.
    Set low and high before sort() to sort a subrange. The bounds are restored
    after sorting. Equal-ranked values need not retain their original order.

    Attributes:
        low (int): Inclusive starting index; initially zero.
        high (int): Inclusive ending index; initially len(arr) - 1.
    """

    def __init__(self, arr: list[Any], comparator: Comparator = DefaultComparator(), reverse: bool = False):
        """
        Initialize sorting state and inclusive bounds for the entire list.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.
        """
        super().__init__(arr, comparator, reverse)
        self.low, self.high = 0, len(arr)-1

    def step(self):
        """
        Do nothing; this recursive algorithm is driven by sort().

        Returns:
            None: No operation is performed; use sort() instead.
        """
        return

    def sort(self):
        """
        Sort the inclusive range in place and return the original list.

        Returns:
            list[Any]: The same list with the requested range sorted in place.

        Raises:
            IndexError: If low is negative or high is outside the list.
        """
        if self.low < 0 or self.high >= len(self.arr):
            raise IndexError('Sort bounds are outside the list')
        if self.low >= self.high:
            return self.arr

        pivot = self._median_of_three(self.arr[self.low],
                                      self.arr[self.high],
                                      self.arr[((self.low+self.high)//2)])
        left, i, right = self.low, self.low, self.high
        while i <= right:
            if self.comparator.compare(self.arr[i], pivot, self.reverse):
                self.arr[left], self.arr[i] = self.arr[i], self.arr[left]
                left += 1
                i += 1
            elif self.comparator.compare(pivot, self.arr[i], self.reverse):
                self.arr[i], self.arr[right] = self.arr[right], self.arr[i]
                right -= 1
            else:
                i += 1

        curr_low, curr_high = self.low, self.high
        if left - curr_low <= curr_high - right:
            self.low, self.high = curr_low, left - 1
            self.sort()
            self.low, self.high = right + 1, curr_high
            self.sort()
        else:
            self.low, self.high = right + 1, curr_high
            self.sort()
            self.low, self.high = curr_low, left - 1
            self.sort()
        self.low, self.high = curr_low, curr_high
        return self.arr

class MergeSort(Sorting):
    """
    A stable bottom-up merge sort using temporary lists for adjacent runs.

    Attributes:
        width (int): Current run width; starts at one and doubles after each step.
    """

    def __init__(self, arr: list[Any], comparator: Comparator = DefaultComparator(), reverse: bool = False):
        """
        Initialize sorting state with runs of width one.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.
        """
        super().__init__(arr, comparator, reverse)
        self.width = 1

    def sort(self):
        """
        Merge progressively wider runs and return the original list.

        Returns:
            list[Any]: The same list with the requested range sorted in place.
        """
        self.iteration = 0
        self.width = 1
        while self.width < len(self.arr):
            self.step()
        return self.arr


    def step(self):
        """
        Merge all adjacent runs of the current width, then double width.

        Returns:
            None: The sorting state and list are updated in place.
        """
        if self.width >= len(self.arr):
            return
        for low in range(0, len(self.arr), 2 * self.width):
            middle = min(low + self.width, len(self.arr))
            high = min(low + 2 * self.width, len(self.arr))
            left, right = self.arr[low:middle], self.arr[middle:high]
            i = j = 0
            result = []
            while i < len(left) and j < len(right):
                if self.comparator.compare(right[j], left[i], self.reverse):
                    result.append(right[j])
                    j += 1
                else:
                    result.append(left[i])
                    i += 1
            self.arr[low:high] = result + left[i:] + right[j:]
        self.width *= 2
        self.iteration += 1

class MergeSortRecursive(Sorting):
    """
    A stable recursive merge sort using temporary lists for each merge.

    Set low and high before sort() to sort a subrange. The bounds are restored
    after sorting.

    Attributes:
        low (int): Inclusive starting index; initially zero.
        high (int): Inclusive ending index; initially len(arr) - 1.
    """

    def __init__(self, arr: list[Any], comparator: Comparator = DefaultComparator(), reverse: bool = False):
        """
        Initialize sorting state and inclusive bounds for the entire list.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.
        """
        super().__init__(arr, comparator, reverse)
        self.low, self.high = 0, len(arr)-1

    def step(self):
        """
        Do nothing; this recursive algorithm is driven by sort().

        Returns:
            None: No operation is performed; use sort() instead.
        """
        return

    def sort(self):
        """
        Sort the inclusive range in place and return the original list.

        Returns:
            list[Any]: The same list with the requested range sorted in place.

        Raises:
            IndexError: If low is negative or high is outside the list.
        """
        if self.low < 0 or self.high >= len(self.arr):
            raise IndexError('Sort bounds are outside the list')
        if self.low >= self.high:
            return self.arr
        middle = (self.low + self.high) // 2
        curr_low, curr_high = self.low, self.high
        self.low, self.high = curr_low, middle
        self.sort()
        self.low, self.high = middle+1, curr_high
        self.sort()
        self.low, self.high = curr_low, curr_high
        left, right = self.arr[self.low:middle + 1], self.arr[middle + 1:self.high + 1]
        i = j = 0
        result = []
        while i < len(left) and j < len(right):
            if self.comparator.compare(right[j], left[i], self.reverse):
                result.append(right[j])
                j += 1
            else:
                result.append(left[i])
                i += 1
        self.arr[self.low:self.high + 1] = result + left[i:] + right[j:]
        return self.arr

class HeapSort(Sorting):
    """
    A heap sort that extracts the latest-ranked value into the sorted suffix.

    Sorting is in place but does not preserve the order of equal-ranked values.
    """

    def __init__(self, arr: list[Any], comparator: Comparator = DefaultComparator(), reverse: bool = False):
        """
        Initialize the list and ordering settings described by Sorting.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Ordering rule; defaults to ascending natural order.
            reverse (bool): Whether to reverse the ordering. Defaults to False.
        """
        super().__init__(arr, comparator, reverse)

    def _adjust(self, index: int, len: int):
        """
        Sift a value down within the first len elements of the list.

        The child subtrees must already be heaps. Values ranked later by the
        comparator rise above values ranked earlier.

        Args:
            index (int): Root of the subtree to repair.
            len (int): Number of elements in the active heap.

        Returns:
            None: The active heap is adjusted in place.
        """

        value = self.arr[index]
        child = 2 * index + 1
        while child < len:
            if child < len - 1 and self.comparator.compare(self.arr[child], self.arr[child + 1], self.reverse):
                child += 1
            if not self.comparator.compare(value, self.arr[child], self.reverse):
                break
            else:
                self.arr[index] = self.arr[child]
                index = child
                child = 2 * index + 1
        self.arr[index] = value
        return

    def sort(self):
        """
        Build the heap, extract its values, and return the original list.

        Returns:
            list[Any]: The same list with the requested range sorted in place.
        """
        self.iteration = 0
        for index in range(len(self.arr) // 2 - 1, -1, -1):
            self._adjust(index, len(self.arr))
        for i in range(len(self.arr) - 1, 0, -1):
            self.step()
        return self.arr

    def step(self):
        """
        Extract one root from the active heap into the sorted suffix.

        The first step builds the heap before extracting its root. Each step
        advances iteration; calls after the last extraction do nothing.

        Returns:
            None: The sorting state and list are updated in place.
        """
        if self.iteration >= len(self.arr) - 1:
            return
        i = len(self.arr)-1 - self.iteration
        self.arr[0], self.arr[i] = self.arr[i], self.arr[0]
        self._adjust(0, i)
        self.iteration += 1

class RadixSort(Sorting):
    """
    An LSD radix sort of nonnegative integers or strings.

    Each step processes one digit or character, starting from the right.
    Each character uses three stable byte passes with 256 buckets to cover
    Unicode, reserving zero for a missing character in shorter strings.
    Strings use Unicode lexicographic order. The reverse flag selects descending
    order; the comparator argument is ignored.

    Attributes:
        place (int): Decimal place processed by the next step; initially one.
    """

    def __init__(self, arr: list[Any],  comparator: Comparator = DefaultComparator(), reverse: bool = False):
        """
        Validate integer or string input and initialize the digit place.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Accepted for interface compatibility; numeric sorting ignores it.
            reverse (bool): Whether to reverse the ordering. Defaults to False.

        Raises:
            TypeError: If values are not all integers or all strings.
            ValueError: If any input value is negative.
        """
        super().__init__(arr, comparator, reverse)
        if not (all(isinstance(value, int) for value in arr)
                or all(isinstance(value, str) for value in arr)):
            raise TypeError('Radix sort requires all integers or all strings')
        if any(isinstance(value, int) and value < 0 for value in arr):
            raise ValueError('Radix sort requires nonnegative integers')
        self.place = 1

    def sort(self):
        """
        Process every decimal place or character and return the original list.

        Returns:
            list[Any]: The same list with the requested range sorted in place.
        """
        self.iteration = 0
        self.place = 1
        if not self.arr:
            return self.arr
        if isinstance(self.arr[0], str):
            for _ in range(max(map(len, self.arr))):
                self.step()
            return self.arr
        maximum = max(self.arr)
        while maximum // self.place:
            self.step()
        return self.arr

    def step(self):
        """
        Distribute by the current digit or character and advance progress.

        Returns:
            None: The sorting state and list are updated in place.
        """
        if not self.arr:
            return
        if isinstance(self.arr[0], str):
            index = max(map(len, self.arr)) - 1 - self.iteration
            if index < 0:
                return
            digits = range(255, -1, -1) if self.reverse else range(256)
            for shift in (0, 8, 16):
                buckets = [[] for _ in range(256)]
                for value in self.arr:
                    character = ord(value[index]) + 1 if index < len(value) else 0
                    digit = (character >> shift) & 255
                    buckets[digit].append(value)
                self.arr[:] = [value for digit in digits for value in buckets[digit]]
            self.iteration += 1
            return
        if max(self.arr) < self.place:
            return
        buckets = [[] for _ in range(10)]
        for value in self.arr:
            digit = (value // self.place) % 10
            buckets[digit].append(value)
        digits = range(9, -1, -1) if self.reverse else range(10)

        result = []
        for digit in digits:
            for value in buckets[digit]:
                result.append(value)
        self.arr[:] = result
        self.place *= 10
        self.iteration += 1

class CountSort(Sorting):
    """
    A counting sort for integers, including negative values.

    Extra space is proportional to the numeric range and input length.
    The reverse flag selects descending numeric order; comparator is ignored.
    Call sort() to perform the whole operation; step() does nothing.
    """

    def __init__(self, arr: list[Any], comparator: Comparator = DefaultComparator(), reverse: bool = False):
        """
        Initialize sorting state and validate integer input.

        Args:
            arr (list[Any]): The list to sort in place; retained by reference.
            comparator (Comparator): Accepted for interface compatibility; numeric sorting ignores it.
            reverse (bool): Whether to reverse the ordering. Defaults to False.

        Raises:
            TypeError: If any input value is not an integer.
        """
        super().__init__(arr, comparator, reverse)
        if any(not isinstance(value, int) for value in self.arr):
            raise TypeError('Counting sort requires integers')

    def sort(self):
        """
        Count occurrences and rebuild the original list in numeric order.

        Returns:
            list[Any]: The same list with the requested range sorted in place.
        """
        if not self.arr:
            return self.arr
        minimum, maximum = min(self.arr), max(self.arr)
        counts = [0] * (maximum - minimum + 1)
        for value in self.arr:
            counts[value - minimum] += 1
        offsets = range(len(counts) - 1, -1, -1) if self.reverse else range(len(counts))

        result = []
        for offset in offsets:
            for _ in range(counts[offset]):
                result.append(offset + minimum)
        self.arr[:] = result
        return self.arr

    def step(self):
        """
        Do nothing; counting sort is performed entirely by sort().

        Returns:
            None: No operation is performed; use sort() instead.
        """
        return
