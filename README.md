# Sorting and hashing

The sorting classes in `algorithms/sorting_array.py` mutate their input when
`sort()` is called and return that same list. Pass `reverse=True` to the
constructor for descending order. `Comparator.compare(a, b, reverse=False)`
returns `True` when `a` belongs before `b` in the requested order, and `False`
otherwise, including ties. The default comparator sorts ascending.

```python
from algorithms.sorting_array import QuickSort, ShellSort, MergeSortRecursive

values = [3, -1, 3, 2]
assert QuickSort(values).sort() is values
assert values == [-1, 2, 3, 3]
ShellSort(values, inc=[5, 3, 1], reverse=True).sort()
assert values == [3, 3, 2, -1]

sorter = MergeSortRecursive(values)
sorter.low, sorter.high = 1, 3
sorter.sort()
assert values == [3, -1, 2, 3]
```

Available classes are `InsetionSort` (existing spelling), `SelectionSort`,
`ShellSort`, `BubbleSort`, `ShakerSort`, `QuickSort`, `QuickSortRecursive`,
`MergeSort`, `MergeSortRecursive`, `HeapSort`, `RadixSort`, and `CountSort`.
Insertion, bubble, shaker, and both merge sorts preserve comparator ties.

`QuickSortRecursive` and `MergeSortRecursive` expose inclusive `low`/`high`
bounds, initially covering the whole list. `ShellSort` requires an `inc` gap
sequence and appends a final gap of one if needed. `RadixSort` accepts only
nonnegative integers; `CountSort` also accepts negatives and uses space
proportional to the value range and input length. Both integer sorts ignore
the comparator argument and use numeric order with the requested `reverse`.

Use `sort()` to run an algorithm to completion. `step()` performs the unit
described in each class's docstring, with algorithm-specific state handling;
it is a no-op for recursive sorts and `CountSort`.

Run the class-based sorting regression suite with `python -m unittest algorithms.test_sorting -v`.

Linked lists expose `head`, `tail`, and nodes with `data` and `next` fields.
Sorting preserves the nodes, their payloads, and list size. Insertion and merge
sort manipulate links directly; the other sorts use an auxiliary list of node
references and relink the result. Square selection caches a minimum per block
of approximately square-root length. Cyclic lists raise `ValueError`.

```python
from hashing import OpenAddressHashTable

table = OpenAddressHashTable(11)
table.insert(1, 'first')
table.insert(12, 'collision')
table.remove(1)
assert table.find(12) == 'collision'
table.update(12, 'updated')
```

The classes are implemented in `hash_table.py` and also exported by `hashing.py`.
Keys must be integers and capacity must be positive. Insert, update, and remove
return a slot/bucket index; missing lookup/removal returns `None`. Duplicate
insertion and missing update raise `KeyError`. A stored `None` value can be
distinguished from an absent key using `_find_entry`.

Separate chaining uses parallel linked lists of keys and values and can exceed
the bucket count. Open addressing and merged (coalesced) chaining have fixed
capacity and raise `OverflowError` when full. Merged-chain removal rebuilds the
table to preserve shared chains, so surviving slot indices may change and
deletion can take quadratic time in a collision-heavy table.

Probing is bounded. Linear probing uses the configured step; quadratic probing
uses squared offsets; rehash probing applies its configured hash function to the
initial index and then to each subsequent occupied index, stopping when an index
repeats. Supply either the table's hash function or a secondary hash function to
`RehashProbingSolver`. All three strategies share a probing parent class. Some
parameter/capacity combinations reach only part of the table. In that case an
insertion can return `None` even if another slot is empty. Deleted slots are
reusable and do not terminate a search.

Hash formula conventions are documented in `algorithms/hash_function.py`: division uses
`(mul_number * key + add_number) % capacity`; multiplication uses the fractional
part of `key * c`; mean-square extracts central decimal digits; construction
adds decimal groups; base conversion evaluates the initial-base digits as a
polynomial in the final base. The last three use the absolute key (or its square).

Run the dependency-free regression suite with the project's interpreter:

```text
python -m unittest discover -v
```
