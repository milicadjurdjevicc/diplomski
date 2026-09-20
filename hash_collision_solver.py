from abc import ABC, abstractmethod
from algorithms.hash_function import HashFunction

DELETED = object()


class HashCollisionSolver(ABC):
    """
    An abstract interface for collision resolution and key lookup.
    """
    @abstractmethod
    def solve_collision(self, keys, key: int, entry: int) -> int | None:
        """
        Find an empty or deleted slot, stopping when probing is exhausted.

        Args:
            keys (list): Slot keys; None marks an unused slot and DELETED a removed entry.
            key (int): The key to insert.
            entry (int): Initial slot index when the table is nonempty.

        Returns:
            int | None: Available slot, or None if no reachable slot is available.
        """
        pass

    @abstractmethod
    def find(self, keys, key: int, entry: int) -> int | None:
        """
        Search for a key, continuing past deleted slots.

        Args:
            keys (list): Slot keys; None marks an unused slot and DELETED a removed entry.
            key (int): The key to find.
            entry (int): Initial slot index when the table is nonempty.

        Returns:
            int | None: Matching slot, or None if the key is absent.
        """
        pass


class _ProbingSolver(HashCollisionSolver):
    """
    Share insertion and lookup logic across bounded probing strategies.
    """
    def solve_collision(self, keys, key: int, entry: int) -> int | None:
        """
        Find an empty or deleted slot in the probe sequence.

        Args:
            keys (list): Slot keys; None marks an unused slot and DELETED a removed entry.
            key (int): The key to insert.
            entry (int): Initial slot index when the table is nonempty.

        Returns:
            int | None: Available slot, or None if no reachable slot is available.
        """
        for index in self._indices(key, entry, len(keys)):
            if keys[index] is None or keys[index] is DELETED:
                return index
        return None

    def find(self, keys, key: int, entry: int) -> int | None:
        """
        Search for a key, continuing past deleted slots.

        Args:
            keys (list): Slot keys; None marks an unused slot and DELETED a removed entry.
            key (int): The key to find.
            entry (int): Initial slot index when the table is nonempty.

        Returns:
            int | None: Matching slot, or None if the key is absent.
        """
        for index in self._indices(key, entry, len(keys)):
            if keys[index] is None:
                return None
            if keys[index] is not DELETED and keys[index] == key:
                return index
        return None

    @abstractmethod
    def _indices(self, key, entry, capacity):
        """
        Generate a bounded sequence of slot indices.

        Args:
            key (int): The key being inserted or searched for.
            entry (int): Initial slot index when capacity is positive.
            capacity (int): Number of slots; zero produces an empty sequence.

        Returns:
            Iterable[int]: Slot indices in probing order, starting with entry.
        """
        pass


class RehashProbingSolver(_ProbingSolver):
    """
    Repeatedly hash the current index, stopping if an index repeats.

    The supplied function may be the table hash function or a secondary one.

    Attributes:
        hashfuncton (HashFunction): Function applied to the current slot index.
    """
    def __init__(self, hashfuncton: HashFunction):
        """
        Initialize the collision strategy.

        Args:
            hashfuncton (HashFunction): Function applied to the initial index and each subsequent index.
        """
        self.hashfuncton = hashfuncton

    def _indices(self, key, entry, capacity):
        """
        Generate the probe sequence, starting at the initial index.

        Args:
            key (int): The key being inserted or searched for; unused by this strategy.
            entry (int): Initial slot index when capacity is positive.
            capacity (int): Number of slots; zero produces an empty sequence.

        Yields:
            int: The next slot, calculated only when the search requests it.
        """
        seen = set()
        while capacity and entry not in seen:
            seen.add(entry)
            yield entry
            entry = self.hashfuncton.hash(entry, capacity)


class LinearProbingCollisionSolver(_ProbingSolver):
    """
    Probe slots at a constant offset from the initial index.

    Attributes:
        step (int): Nonzero signed distance between probes.
    """
    def __init__(self, step: int = 1):
        """
        Initialize the collision strategy.

        Args:
            step (int): Nonzero signed probe increment. Defaults to one.

        Raises:
            ValueError: If step is not a nonzero integer.
        """
        if not isinstance(step, int) or step == 0:
            raise ValueError('Probing step must be a nonzero integer')
        self.step = step

    def _indices(self, key, entry, capacity):
        """
        Generate the probe sequence, starting at the initial index.

        Args:
            key (int): The key being inserted or searched for; unused by this strategy.
            entry (int): Initial slot index when capacity is positive.
            capacity (int): Number of slots; zero produces an empty sequence.

        Returns:
            list(int): The slots to examine in order;
        """
        indices = []
        for i in range(capacity):
            new_entry = (entry + i * self.step) % capacity
            if new_entry in indices: break
            indices.append(new_entry)
        return indices


class QuadraticProbingCollisionSolver(_ProbingSolver):
    """
    Probe slots at squared offsets from the initial index.
    """
    def _indices(self, key, entry, capacity):
        """
        Generate the probe sequence, starting at the initial index.

        Args:
            key (int): The key being inserted or searched for; unused by this strategy.
            entry (int): Initial slot index when capacity is positive.
            capacity (int): Number of slots; zero produces an empty sequence.

        Returns:
            list(int): The slots to examine in order;
        """

        indices = []
        for i in range(capacity):
            new_entry = (entry + i * i) % capacity
            if new_entry not in indices:
                indices.append(new_entry)
        return indices
