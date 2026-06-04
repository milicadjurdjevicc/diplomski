from abc import abstractmethod, ABC
from typing import Any, Protocol


class Comparator(ABC):

    @abstractmethod
    def compare(self,  obj1: Any, obj2: Any) -> int:
        pass


class DefaultComparator(Comparator):

    def compare(self, obj1: Any, obj2: Any) -> int:
        if obj1 < obj2: return 1
        if obj1 > obj2: return -1
        return 0
