from abc import abstractmethod, ABC
from typing import Any, Protocol


class Comparator(ABC):

    """
    An abstract ordering rule used to compare two values to determine their ordering.
    """
    @abstractmethod
    def compare(self,  obj1: Any, obj2: Any) -> int:
        """
        Compare two values to determine their ordering.

        Args:
            obj1 (Any): The first value to compare.
            obj2 (Any): The second value to compare.

        Returns:
            int: Positive if obj1 comes first, negative if obj2 comes first, or zero for equal ordering.
        """
        pass


class DefaultComparator(Comparator):

    """
    An ordering rule placing smaller values before larger values.
    """
    def compare(self, obj1: Any, obj2: Any) -> int:
        if obj1 < obj2: return 1
        if obj1 > obj2: return -1
        return 0
