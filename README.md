# Sorting and hashing

All sorting functions mutate their input and return that same object. Use
`reverse=True` for descending order. `Comparator.compare(a, b)` must return a
positive number when `a` belongs before `b`, a negative number when it belongs
after `b`, and zero for equal ordering. The default comparator sorts ascending.

```python
from sorting_array import quick_sort, shell_sort
from linked_list import LinkedList
from sorting_linked_list import merge_sort_linked_list

values = [3, -1, 3, 2]
quick_sort(values)
shell_sort(values, inc=[5, 3, 1], reverse=True)
chain = LinkedList(values)
merge_sort_linked_list(chain)
assert list(chain) == [-1, 2, 3, 3]
```

`quick_sort_r` and `merge_sort_r` accept inclusive `low`/`high` bounds.
Shell sort adds a final gap of one if needed. Linked-list shell sort accepts
either a positive starting increment (repeatedly halved) or a gap sequence.
Radix sort accepts nonnegative integers; counting sort also accepts negatives. Counting sort
requires memory proportional to the range of values. Linked-list integer sorts
apply an additional merge sort when given a custom comparator.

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

Hash formula conventions are documented in `hash_function.py`: division uses
`(mul_number * key + add_number) % capacity`; multiplication uses the fractional
part of `key * c`; mean-square extracts central decimal digits; construction
adds decimal groups; base conversion evaluates the initial-base digits as a
polynomial in the final base. The last three use the absolute key (or its square).

Run the dependency-free regression suite with the project's interpreter:

```text
python -m unittest discover -v
```
