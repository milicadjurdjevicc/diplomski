from abc import abstractmethod, ABC
from typing import Any


class Comparator(ABC):

    """
    An abstract ordering rule used to compare two values to determine their ordering.
    """
    @abstractmethod
    def compare(self, obj1: Any, obj2: Any, reverse: bool = False) -> bool:
        """
        Compare two values to determine their ordering.

        Args:
            obj1 (Any): The first value to compare.
            obj2 (Any): The second value to compare.
            reverse (bool): Whether to reverse the ordering. Defaults to False.

        Returns:
            bool: True if obj1 comes before obj2 in the requested order;
                False otherwise, including equal ordering.
        """
        pass


class DefaultComparator(Comparator):

    """
    An ordering rule placing smaller values before larger values.
    """
    def compare(self, obj1: Any, obj2: Any, reverse: bool = False) -> bool:
        if reverse: return obj1 > obj2
        return obj1 < obj2
