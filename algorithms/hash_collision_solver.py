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
            list[int]: Slot indices in probing order, starting with entry.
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

    def _indices(self, key, entry, capacity) -> list[int]:
        """
        Generate the probe sequence, starting at the initial index.

        Args:
            key (int): The key being inserted or searched for; unused by this strategy.
            entry (int): Initial slot index when capacity is positive.
            capacity (int): Number of slots; zero produces an empty sequence.

        Returns:
            list[int]: Distinct slots to examine in probing order.
        """
        indices = []
        seen = set()
        while capacity and entry not in seen:
            seen.add(entry)
            indices.append(entry)
            entry = self.hashfuncton.hash(entry, capacity)
        return indices


class DoubleHashingCollisionSolver(_ProbingSolver):
    """
    Probe with a fixed, key-dependent step supplied by a second hash function.

    The table supplies the initial index from its primary hash function.
    Subsequent indices are (entry + i * step) modulo capacity, where step is
    hashfunction.hash(key, capacity). A zero result is replaced with one.
    The secondary function hashes the original key, not the current index.

    A step coprime to capacity visits every slot. Otherwise, probing stops
    when it returns to the initial index, even if other slots remain empty.
    Prime capacities ensure full coverage for every nonzero step.

    Attributes:
        hashfunction (HashFunction): Secondary hash function determining the step.
    """
    def __init__(self, hashfunction: HashFunction):
        """
        Initialize the double-hashing strategy.

        Args:
            hashfunction (HashFunction): Secondary hash function, retained by
                reference. Its behavior must remain consistent while keys are stored.
        """
        self.hashfunction = hashfunction

    def _indices(self, key, entry, capacity) -> list[int]:
        """
        Generate distinct probe indices, starting with the primary hash index.

        The secondary hash is calculated once when capacity is greater than one.

        Args:
            key (int): Original key used to calculate the probe step.
            entry (int): Initial slot index when capacity is positive.
            capacity (int): Number of slots; zero produces an empty sequence.

        Returns:
            list[int]: Distinct slots to examine in probing order.

        Raises:
            ValueError: If the secondary hash returns an invalid slot index.
        """
        if not capacity:
            return []
        indices = [entry]
        if capacity == 1:
            return indices
        step = self.hashfunction.hash(key, capacity)
        if not isinstance(step, int) or not 0 <= step < capacity:
            raise ValueError('Secondary hash function returned an invalid slot')
        if step == 0:
            step = 1
        index = (entry + step) % capacity
        while index != entry:
            indices.append(index)
            index = (index + step) % capacity
        return indices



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
