from abc import ABC, abstractmethod
from typing import Any
from algorithms.hash_collision_solver import DELETED, HashCollisionSolver, LinearProbingCollisionSolver
from algorithms.hash_function import HashFunction, DivisionHashFunction, _validate
from data_structures.linked_list import LinkedList


class HashTable(ABC):
    """
    An abstract hash table with integer keys and configurable hashing.

    Keys are unique and values may include None. Resizing is explicit: call
    needs_rehash() to check the load factor, then rehash() to resize the table.
    Insertion does not resize automatically. Rehashing may change entry indices.

    Attributes:
        keys (list): Key storage, organized according to the collision strategy.
        values (list): Value storage corresponding to keys.
        size (int): Number of stored key-value pairs.
        capacity (int): Number of slots for key-value pairs.
        hashfunction (HashFunction): Function mapping keys to initial slots.
        rehash_threshold (float): Positive load factor at which growth is suggested.
    """
    def __init__(self, size: int, hashfunction: HashFunction | None = None, rehash_threshold: float = 0.5):
        """
        Initialize an empty hash table.

        The size argument sets capacity; the stored entry count starts at zero.
        An explicitly supplied hash strategy is retained by reference and must
        remain consistent. Omitting it creates a separate strategy per table.

        Args:
            size (int): Positive number of slots or buckets.
            hashfunction (HashFunction | None): Hash strategy retained by reference.
                None creates a new division hash function for this table.
            rehash_threshold (float): Load-factor threshold with 0 < threshold <= 1.
                Defaults to 0.5; does not trigger automatic resizing.

        Raises:
            ValueError: If size is not a positive integer.
                Also raised if rehash_threshold is not a number in (0, 1].
        """
        _validate(0, size)
        if not isinstance(rehash_threshold, (int, float)) or not 0 < rehash_threshold <= 1:
            raise ValueError('Rehash threshold must be a number in (0, 1]')
        self._initiate_keys_values(size)
        self.size = 0
        self.capacity = size
        self.hashfunction = DivisionHashFunction() if hashfunction is None else hashfunction
        self.rehash_threshold = rehash_threshold

    def calculate_hash(self, key: int) -> int:
        """
        Calculate and validate the initial index for a key.

        Args:
            key (int): The key to hash.

        Returns:
            int: A valid slot or bucket index.

        Raises:
            TypeError: If key is not an integer.
            ValueError: If the hash function returns an invalid index.
        """
        _validate(key, self.capacity)
        entry = self.hashfunction.hash(key, self.capacity)
        if not isinstance(entry, int) or not 0 <= entry < self.capacity:
            raise ValueError('Hash function returned an invalid slot')
        return entry

    @abstractmethod
    def insert(self, key: int, value: Any) -> int | None:
        """
        Insert a new key-value pair into the table.

        Args:
            key (int): The key identifying the entry.
            value (Any): The value to store.

        Returns:
            int | None: The inserted slot or bucket, or None if probing cannot
                reach an available slot.

        Raises:
            KeyError: If the key already exists.
            OverflowError: If a fixed-capacity table is full.
        """
        pass

    @abstractmethod
    def update(self, key: int, value: Any) -> int:
        """
        Replace the value associated with an existing key.

        Args:
            key (int): The key identifying the entry.
            value (Any): The value to store.

        Returns:
            int: The slot or bucket containing the updated entry.

        Raises:
            KeyError: If the key is absent.
        """
        pass

    @abstractmethod
    def remove(self, key: int) -> int | None:
        """
        Remove the entry associated with the key.

        Args:
            key (int): The key identifying the entry.

        Returns:
            int | None: The removed entry's former index, or None if absent.
        """
        pass

    @abstractmethod
    def find(self, key: int) -> Any | None:
        """
        Find the value associated with the key.

        A stored None value also returns None; use _find_entry to check membership.

        Args:
            key (int): The key identifying the entry.

        Returns:
            Any | None: The stored value, or None if the key is absent.
        """
        pass

    @abstractmethod
    def _find_entry(self, key: int) -> int | None:
        """
        Locate the slot or bucket containing the key.

        Args:
            key (int): The key identifying the entry.

        Returns:
            int | None: The entry's index, or None if the key is absent.
        """
        pass

    @abstractmethod
    def __str__(self):
        """
        Return a string representation of the stored key-value pairs.

        Returns:
            str: Occupied entry indices mapped to their key-value pairs.
        """
        pass

    @abstractmethod
    def _initiate_keys_values(self, size: int) -> None:
        """
        Replace key and value storage with empty arrays.

        Args:
            size (int): Validated positive number of slots to allocate.

        This internal helper does not change the entry count or capacity.
        Subclasses override it to allocate their own storage layout.
        """
        pass

    @abstractmethod
    def rehash(self, new_capacity: int) -> None:
        """
        Rebuild the table at the requested capacity using its hash strategy.

        Resizing may grow or shrink storage, or rebuild it at the same capacity.
        Stored values are preserved by reference; entry indices may change.
        A failed rebuild restores the original storage and entry count.

        Args:
            new_capacity (int): Positive target number of slots or buckets.

        Raises:
            ValueError: If new_capacity is not a positive integer or the hash
                function returns an invalid index.
            OverflowError: If the collision strategy cannot fit all entries.
        """
        pass

    def needs_rehash(self) -> bool:
        """
        Check whether the current load factor reaches the configured threshold.

        Returns:
            bool: True when size / capacity >= rehash_threshold. This method
                does not resize the table or predict probe exhaustion.
        """
        return (self.size / self.capacity) >= self.rehash_threshold

class OpenAddressHashTable(HashTable):
    """
    A hash table resolving collisions through probing, with explicit resizing.

    Deleted slots retain a sentinel to preserve lookup paths and can be reused.
    Some probe sequences exhaust reachable slots before the table is full.

    Attributes:
        keys (list): Key storage, organized according to the collision strategy.
        values (list): Value storage corresponding to keys.
        size (int): Number of stored key-value pairs.
        capacity (int): Number of slots for key-value pairs.
        hashfunction (HashFunction): Function mapping keys to initial indices.
        collisionsolver (HashCollisionSolver): Strategy used to probe occupied slots.
        DELETED (object): Sentinel marking a removed entry.
        rehash_threshold (float): Load factor at which needs_rehash returns True.
    """
    def __init__(self, size: int,
                 collisionsolver: HashCollisionSolver | None = None,
                 hashfunction: HashFunction | None = None,
                 rehash_threshold: float = 0.5):
        """
        Initialize empty probing slots with an entry count of zero.

        Args:
            size (int): Positive initial slot count; limits entries until rehashing.
            collisionsolver (HashCollisionSolver | None): Probing strategy retained by
                reference. None creates a new linear solver for this table.
            hashfunction (HashFunction | None): Hash strategy retained by reference.
                None creates a new division hash function for this table.
            rehash_threshold (float): Load-factor threshold in (0, 1];
                defaults to 0.5. Growth must be requested with rehash().

        Raises:
            ValueError: If size is not a positive integer.
                Also raised if rehash_threshold is not a number in (0, 1].
        """
        super().__init__(size, hashfunction, rehash_threshold)
        self.collisionsolver = LinearProbingCollisionSolver() if collisionsolver is None else collisionsolver
        self.DELETED = DELETED

    def update(self, key: int, value: Any):
        """
        Replace the value associated with an existing key.

        Args:
            key (int): The key identifying the entry.
            value (Any): The value to store.

        Returns:
            int: The slot or bucket containing the updated entry.

        Raises:
            KeyError: If the key is absent.
        """
        entry = self._find_entry(key)
        if entry is None:
            raise KeyError(f'Key {key} not in hash table')
        self.values[entry] = value
        return entry

    def insert(self, key: int, value: Any):
        """
        Insert a new key-value pair into the table.

        Args:
            key (int): The key identifying the entry.
            value (Any): The value to store.

        Returns:
            int | None: Inserted slot, or None if the probe sequence is exhausted.

        Raises:
            KeyError: If the key already exists.
            OverflowError: If a fixed-capacity table is full.
        """
        if self._find_entry(key) is not None:
            raise KeyError('Key already exists')
        if self.size == self.capacity:
            raise OverflowError('Table is full')
        entry = self.calculate_hash(key)
        if self.keys[entry] is not None and self.keys[entry] is not DELETED:
            entry = self.collisionsolver.solve_collision(self.keys, key, entry)
        if entry is not None:
            self.keys[entry] = key
            self.values[entry] = value
            self.size += 1
        return entry

    def remove(self, key: int):
        """
        Remove the entry associated with the key.

        Args:
            key (int): The key identifying the entry.

        Returns:
            int | None: The removed entry's former index, or None if absent.
        """
        entry = self._find_entry(key)
        if entry is not None:
            self.keys[entry] = DELETED
            self.values[entry] = None
            self.size -= 1
        return entry

    def _find_entry(self, key: int):
        """
        Locate the slot or bucket containing the key.

        Args:
            key (int): The key identifying the entry.

        Returns:
            int | None: The entry's index, or None if the key is absent.
        """
        entry = self.calculate_hash(key)
        if self.keys[entry] == key:
            return entry
        if self.keys[entry] is None:
            return None
        return self.collisionsolver.find(self.keys, key, entry)

    def find(self, key: int):
        """
        Find the value associated with the key.

        A stored None value also returns None; use _find_entry to check membership.

        Args:
            key (int): The key identifying the entry.

        Returns:
            Any | None: The stored value, or None if the key is absent.
        """
        entry = self._find_entry(key)
        if entry is None: return None
        return self.values[entry]

    def __str__(self):
        """
        Return a string representation of the stored key-value pairs.

        Returns:
            str: Occupied entry indices mapped to their key-value pairs.
        """
        return '\n'.join(f'{i}: {(key, self.values[i])!r}'
                         for i, key in enumerate(self.keys)
                         if key is not None and key is not DELETED) or '{}'

    def rehash(self, new_capacity: int) -> None:
        """
        Reinsert live entries into new probing storage, discarding deleted slots.

        The capacity may grow, shrink, or stay the same. Slot indices may change.
        If reinsertion fails, the original storage and entry count are restored.

        Args:
            new_capacity (int): Positive slot count, at least the entry count.

        Raises:
            ValueError: If new_capacity is not a positive integer or hashing
                returns an invalid index.
            OverflowError: If new_capacity is smaller than the entry count or
                the probe sequence cannot place every entry.
        """
        _validate(0, new_capacity)
        if new_capacity < self.size:
            raise OverflowError('New capacity cannot hold all entries')

        old_capacity = self.capacity
        old_size = self.size
        old_keys = self.keys
        old_values = self.values

        try:
            self._initiate_keys_values(new_capacity)
            self.size = 0
            self.capacity = new_capacity
            for i in range(old_capacity):
                if old_keys[i] is None or old_keys[i] is DELETED:
                    continue
                if self.insert(old_keys[i], old_values[i]) is None:
                    raise OverflowError('Cannot rehash all entries with this probing strategy')
        except Exception:
            self.keys, self.values = old_keys, old_values
            self.capacity, self.size = old_capacity, old_size
            raise

    def _initiate_keys_values(self, size: int) -> None:
        """
        Allocate empty key and value arrays without changing size or capacity.

        Args:
            size (int): Validated positive number of slots.
        """
        self.keys = [None for _ in range(size)]
        self.values = [None for _ in range(size)]


class SeparateChainingHashTable(HashTable):
    """
    A hash table storing colliding keys and values in parallel linked lists.

    The number of entries may exceed the number of buckets.
    Each key and value occupy matching positions in parallel bucket lists.
    Buckets are resized only by an explicit call to rehash().
    Rehashing is suggested when the entry count divided by the bucket count
    reaches the threshold, which may exceed one.

    Attributes:
        keys (list[LinkedList]): One linked list of keys per bucket.
        values (list[LinkedList]): Parallel lists of corresponding values.
        size (int): Number of stored key-value pairs.
        capacity (int): Number of slots or buckets.
        hashfunction (HashFunction): Function mapping keys to initial indices.
        rehash_threshold (float): Positive finite load factor at which needs_rehash returns True.
    """
    def __init__(self, size: int, hashfunction: HashFunction | None = None,
                 rehash_threshold: float = 0.5):
        """
        Initialize two empty linked lists per bucket and zero stored entries.

        Args:
            size (int): Positive initial bucket count, not an entry limit.
            hashfunction (HashFunction | None): Hash strategy retained by reference.
                None creates a new division hash function for this table.
            rehash_threshold (float): Positive finite load-factor threshold,
                which may exceed one. Defaults to 0.5. Resize with rehash().

        Raises:
            ValueError: If size is not a positive integer.
                Also raised if rehash_threshold is not a positive finite number.
        """
        super().__init__(size, hashfunction, 1)
        if not isinstance(rehash_threshold, (int, float)) or not 0 < rehash_threshold < float('inf'):
            raise ValueError('Rehash threshold must be a positive finite number')
        self.rehash_threshold = rehash_threshold

    def _initiate_keys_values(self, size: int) -> None:
        """
        Replace storage with independent empty key and value lists per bucket.

        Args:
            size (int): Validated positive bucket count.

        The entry count and capacity are managed by the caller.
        """
        self.keys = [LinkedList() for _ in range(size)]
        self.values = [LinkedList() for _ in range(size)]

    def insert(self, key: int, value: Any):
        """
        Insert a new key-value pair into the table.

        Args:
            key (int): The key identifying the entry.
            value (Any): The value to store.

        Returns:
            int: The slot or bucket containing the inserted entry.

        Raises:
            KeyError: If the key already exists.
        """
        if self._find_entry(key) is not None:
            raise KeyError('Key already exists')
        entry = self.calculate_hash(key)
        self.keys[entry].add_to_back(key)
        self.values[entry].add_to_back(value)
        self.size += 1
        return entry

    def remove(self, key: int):
        """
        Remove the entry associated with the key.

        Args:
            key (int): The key identifying the entry.

        Returns:
            int | None: The removed entry's former index, or None if absent.
        """
        entry = self._find_entry(key)
        if entry is None:
            return None
        key_list, value_list = self.keys[entry], self.values[entry]
        key_node, value_node = key_list.head, value_list.head
        previous_key = previous_value = None
        while key_node.info != key:
            previous_key, previous_value = key_node, value_node
            key_node, value_node = key_node.next, value_node.next
        for chain, previous, node in ((key_list, previous_key, key_node),
                                      (value_list, previous_value, value_node)):
            if previous is None:
                chain.head = node.next
            else:
                previous.next = node.next
            node.next = None
        self.size -= 1
        return entry

    def _find_entry(self, key: int):
        """
        Locate the slot or bucket containing the key.

        Args:
            key (int): The key identifying the entry.

        Returns:
            int | None: The entry's index, or None if the key is absent.
        """
        entry = self.calculate_hash(key)
        return entry if self.keys[entry].contains(key) else None

    def find(self, key: int):
        """
        Find the value associated with the key.

        A stored None value also returns None; use _find_entry to check membership.

        Args:
            key (int): The key identifying the entry.

        Returns:
            Any | None: The stored value, or None if the key is absent.
        """
        entry = self.calculate_hash(key)
        key_node, value_node = self.keys[entry].head, self.values[entry].head
        while key_node is not None:
            if key_node.info == key:
                return value_node.info
            key_node, value_node = key_node.next, value_node.next
        return None

    def update(self, key: int, value: Any):
        """
        Replace the value associated with an existing key.

        Args:
            key (int): The key identifying the entry.
            value (Any): The value to store.

        Returns:
            int: The slot or bucket containing the updated entry.

        Raises:
            KeyError: If the key is absent.
        """
        entry = self.calculate_hash(key)
        key_node, value_node = self.keys[entry].head, self.values[entry].head
        while key_node is not None:
            if key_node.info == key:
                value_node.info = value
                return entry
            key_node, value_node = key_node.next, value_node.next
        raise KeyError(f'Key {key} not in hash table')

    def __str__(self):
        """
        Return a string representation of the stored key-value pairs.

        Returns:
            str: Occupied entry indices mapped to their key-value pairs.
        """
        entries = {}
        for i, (keys, values) in enumerate(zip(self.keys, self.values)):
            key_node, value_node = keys.head, values.head
            pairs = []
            while key_node is not None:
                pairs.append((key_node.info, value_node.info))
                key_node, value_node = key_node.next, value_node.next
            if pairs:
                entries[i] = pairs
        return '\n'.join(f'{i}: {pairs!r}' for i, pairs in entries.items()) or '{}'

    def rehash(self, new_capacity: int) -> None:
        """
        Reinsert every linked-list entry into new buckets.

        Any positive bucket count is allowed, including counts smaller than
        the number of entries. Bucket indices may change. Values are retained
        by reference. A failed rebuild restores the original lists and counts.

        Args:
            new_capacity (int): Positive target bucket count.

        Raises:
            ValueError: If new_capacity is not a positive integer or the hash
                function returns an invalid index.
        """
        _validate(0, new_capacity)
        old_capacity, old_size = self.capacity, self.size
        old_keys, old_values = self.keys, self.values
        try:
            self._initiate_keys_values(new_capacity)
            self.capacity, self.size = new_capacity, 0
            for i in range(old_capacity):
                key_node, value_node = old_keys[i].head, old_values[i].head
                while key_node is not None:
                    self.insert(key_node.info, value_node.info)
                    key_node, value_node = key_node.next, value_node.next
        except Exception:
            self.keys, self.values = old_keys, old_values
            self.capacity, self.size = old_capacity, old_size
            raise


class MergedChainingHashTable(HashTable):
    """
    A hash table storing coalesced chains within explicitly resizable slots.

    Collisions use the first free slot and append it to the existing chain.

    Removal rebuilds the table to preserve shared chain roots. Surviving entries
    may move to different slots.

    Attributes:
        keys (list[list]): Entries containing a key and the next slot index.
        values (list[list]): Single-element lists containing stored values.
        size (int): Number of stored key-value pairs.
        capacity (int): Number of slots or buckets.
        hashfunction (HashFunction): Function mapping keys to initial indices.
        free (int | None): First empty slot, or None when full.
        rehash_threshold (float): Load factor at which needs_rehash returns True.
    """
    def __init__(self, size: int, hashfunction: HashFunction | None = None,
                 rehash_threshold: float = 0.5):
        """
        Initialize empty chain slots, zero entries, and the free-slot index.

        Args:
            size (int): Positive initial slot count; limits entries until rehashing.
            hashfunction (HashFunction | None): Hash strategy retained by reference.
                None creates a new division hash function for this table.
            rehash_threshold (float): Load-factor threshold in (0, 1];
                defaults to 0.5. Growth must be requested with rehash().

        Raises:
            ValueError: If size is not a positive integer.
                Also raised if rehash_threshold is not a number in (0, 1].
        """
        super().__init__(size, hashfunction, rehash_threshold)

    def insert(self, key: int, value: Any):
        """
        Insert a new key-value pair into the table.

        Args:
            key (int): The key identifying the entry.
            value (Any): The value to store.

        Returns:
            int: The slot or bucket containing the inserted entry.

        Raises:
            KeyError: If the key already exists.
            OverflowError: If a fixed-capacity table is full.
        """
        if self._find_entry(key) is not None:
            raise KeyError('Key already exists')
        if self.size == self.capacity:
            raise OverflowError('Table is full')
        entry = self.calculate_hash(key)
        if self.keys[entry][0] is not None:
            last = entry
            while self.keys[last][1] is not None:
                last = self.keys[last][1]
            entry = self.free
            self.keys[last][1] = entry
        self.keys[entry] = [key, None]
        self.values[entry] = [value]
        self.size += 1
        self.free = None
        for i, item in enumerate(self.keys):
            if item[0] is None:
                self.free = i
                break
        return entry

    def remove(self, key: int):
        """
        Remove the entry associated with the key.

        Rebuild the remaining chains; surviving slot indices may change.

        Args:
            key (int): The key identifying the entry.

        Returns:
            int | None: The removed entry's former index, or None if absent.
        """
        entry = self._find_entry(key)
        if entry is None:
            return None
        remaining = []
        for i in range(self.capacity):
            if self.keys[i][0] is not None and i != entry:
                remaining.append((self.keys[i][0], self.values[i][0]))
        self._initiate_keys_values(self.capacity)
        self.size, self.free = 0, 0
        for stored, value in remaining:
            self.insert(stored, value)
        return entry

    def update(self, key: int, value: Any):
        """
        Replace the value associated with an existing key.

        Args:
            key (int): The key identifying the entry.
            value (Any): The value to store.

        Returns:
            int: The slot or bucket containing the updated entry.

        Raises:
            KeyError: If the key is absent.
        """
        entry = self._find_entry(key)
        if entry is None:
            raise KeyError(f'Key {key} not in hash table')
        self.values[entry][0] = value
        return entry

    def _find_entry(self, key: int):
        """
        Locate the slot or bucket containing the key.

        Args:
            key (int): The key identifying the entry.

        Returns:
            int | None: The entry's index, or None if the key is absent.
        """
        entry = self.calculate_hash(key)
        while entry is not None:
            if self.keys[entry][0] == key:
                return entry
            entry = self.keys[entry][1]
        return None

    def find(self, key: int):
        """
        Find the value associated with the key.

        A stored None value also returns None; use _find_entry to check membership.

        Args:
            key (int): The key identifying the entry.

        Returns:
            Any | None: The stored value, or None if the key is absent.
        """
        entry = self._find_entry(key)
        return None if entry is None else self.values[entry][0]

    def __str__(self):
        """
        Return a string representation of the stored key-value pairs.

        Returns:
            str: Occupied entry indices mapped to their key-value pairs.
        """
        return '\n'.join(f'{i}: {(item[0], self.values[i][0])!r}'
                         for i, item in enumerate(self.keys)
                         if item[0] is not None) or '{}'

    def _initiate_keys_values(self, size: int) -> None:
        """
        Allocate empty chain storage and reset the first free slot to zero.

        Args:
            size (int): Validated positive slot count.

        Keys contain [key, next_index] pairs and values contain [value] lists.
        Empty slots use [None, None] and [None], respectively. The caller
        manages the entry count and capacity.
        """
        self.keys = [[None, None] for _ in range(size)]
        self.values = [[None] for _ in range(size)]
        self.free = 0

    def rehash(self, new_capacity: int) -> None:
        """
        Rebuild coalesced chains and the free-slot index at a new capacity.

        The capacity may grow, shrink, or stay the same. Each occupied slot is
        reinserted once, including entries in shared chains. Slot indices may
        change. A failed rebuild restores the original storage and free slot.

        Args:
            new_capacity (int): Positive slot count, at least the entry count.

        Raises:
            ValueError: If new_capacity is not a positive integer or the hash
                function returns an invalid index.
            OverflowError: If new_capacity is smaller than the entry count.
        """
        _validate(0, new_capacity)
        if new_capacity < self.size:
            raise OverflowError('New capacity cannot hold all entries')
        old_capacity, old_size = self.capacity, self.size
        old_keys, old_values = self.keys, self.values
        old_free = self.free
        try:
            self._initiate_keys_values(new_capacity)
            self.capacity, self.size = new_capacity, 0
            for i in range(old_capacity):
                if old_keys[i][0] is not None:
                    self.insert(old_keys[i][0], old_values[i][0])
        except Exception:
            self.keys, self.values = old_keys, old_values
            self.capacity, self.size = old_capacity, old_size
            self.free = old_free
            raise
