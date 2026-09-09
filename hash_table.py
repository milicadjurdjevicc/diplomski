from abc import ABC, abstractmethod
from typing import Any
from hash_collision_solver import DELETED, HashCollisionSolver, LinearProbingCollisionSolver
from hash_function import HashFunction, DivisionHashFunction, _validate
from linked_list import LinkedList


class HashTable(ABC):
    """
    An abstract hash table with integer keys and configurable hashing.

    Attributes:
        keys (list): Key storage, organized according to the collision strategy.
        values (list): Value storage corresponding to keys.
        size (int): Number of stored key-value pairs.
        capacity (int): Number of slots for key-value pairs.
        hashfunction (HashFunction): Function mapping keys to initial slots.
    """
    def __init__(self, size: int, hashfunction: HashFunction = DivisionHashFunction()):
        """
        Initialize an empty hash table.

        Args:
            size (int): Positive number of slots or buckets.
            hashfunction (HashFunction): Hash strategy; defaults to division hashing.

        Raises:
            ValueError: If size is not a positive integer.
        """
        _validate(0, size)
        self.keys = [None for _ in range(size)]
        self.values = [None for _ in range(size)]
        self.size = 0
        self.capacity = size
        self.hashfunction = hashfunction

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
    def insert(self, key: int, value: Any) -> int:
        """
        Insert a new key-value pair into the table.

        Args:
            key (int): The key identifying the entry.
            value (Any): The value to store.

        Returns:
            int: The slot or bucket containing the inserted entry .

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
            str: A dictionary-style representation of the current entries.
        """
        pass


class OpenAddressHashTable(HashTable):
    """
    A fixed-capacity hash table resolving collisions through probing.

    Attributes:
        keys (list): Key storage, organized according to the collision strategy.
        values (list): Value storage corresponding to keys.
        size (int): Number of stored key-value pairs.
        capacity (int): Number of slots for key-value pairs.
        hashfunction (HashFunction): Function mapping keys to initial indices.
        collisionsolver (HashCollisionSolver): Strategy used to probe occupied slots.
        DELETED (object): Sentinel marking a removed entry.
    """
    def __init__(self, size: int,
                 collisionsolver: HashCollisionSolver = LinearProbingCollisionSolver(),
                 hashfunction: HashFunction = DivisionHashFunction()):
        """
        Initialize an empty hash table.

        Args:
            size (int): Positive number of slots or buckets.
            collisionsolver (HashCollisionSolver): Probing strategy; defaults to linear probing.
            hashfunction (HashFunction): Hash strategy; defaults to division hashing.

        Raises:
            ValueError: If size is not a positive integer.
        """
        super().__init__(size, hashfunction)
        self.collisionsolver = collisionsolver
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
            str: A dictionary-style representation of the current entries.
        """
        return str({key: self.values[i] for i, key in enumerate(self.keys)
                    if key is not None and key is not DELETED})


class SeparateChainingHashTable(HashTable):
    """
    A hash table storing colliding keys and values in parallel linked lists.

    The number of entries may exceed the number of buckets.

    Attributes:
        keys (list[LinkedList]): One linked list of keys per bucket.
        values (list[LinkedList]): Parallel lists of corresponding values.
        size (int): Number of stored key-value pairs.
        capacity (int): Number of slots or buckets.
        hashfunction (HashFunction): Function mapping keys to initial indices.
    """
    def __init__(self, size: int, hashfunction: HashFunction = DivisionHashFunction()):
        """
        Initialize an empty hash table.

        Args:
            size (int): Positive number of slots or buckets.
            hashfunction (HashFunction): Hash strategy; defaults to division hashing.

        Raises:
            ValueError: If size is not a positive integer.
        """
        super().__init__(size, hashfunction)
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
            str: A dictionary-style representation of the current entries.
        """
        entries = {}
        for keys, values in zip(self.keys, self.values):
            key_node, value_node = keys.head, values.head
            while key_node is not None:
                entries[key_node.info] = value_node.info
                key_node, value_node = key_node.next, value_node.next
        return str(entries)


class MergedChainingHashTable(HashTable):
    """
    A fixed-capacity hash table storing coalesced chains within its slots.

    Removal rebuilds the table to preserve shared chain roots. Surviving entries
    may move to different slots.

    Attributes:
        keys (list[list]): Entries containing a key and the next slot index.
        values (list[list]): Single-element lists containing stored values.
        size (int): Number of stored key-value pairs.
        capacity (int): Number of slots or buckets.
        hashfunction (HashFunction): Function mapping keys to initial indices.
        free (int | None): First empty slot, or None when full.
    """
    def __init__(self, size: int, hashfunction: HashFunction = DivisionHashFunction()):
        """
        Initialize an empty hash table.

        Args:
            size (int): Positive number of slots or buckets.
            hashfunction (HashFunction): Hash strategy; defaults to division hashing.

        Raises:
            ValueError: If size is not a positive integer.
        """
        super().__init__(size, hashfunction)
        self.keys = [[None, None] for _ in range(size)]
        self.values = [[None] for _ in range(size)]
        self.free = 0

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
        for i, item in enumerate(self.keys):
            if item[0] is None:
                self.free = i
                break;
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
            if self.keys[i][0] is not None and i!= entry:
                remaining.append((self.keys[i][0], self.values[i][0]))
        self.keys = [[None, None] for _ in range(self.capacity)]
        self.values = [[None] for _ in range(self.capacity)]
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
            str: A dictionary-style representation of the current entries.
        """
        return str({item[0]: self.values[i][0] for i, item in enumerate(self.keys)
                    if item[0] is not None})
