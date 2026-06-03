from abc import abstractmethod, ABC
from typing import Any


class Comparator(ABC):

    @abstractmethod
    def compare(self,  obj1: Any, obj2: Any):
        pass

    @abstractmethod
    def equal(self, obj1: Any, obj2: Any):
        pass

class DefaultComparator(Comparator):

    def compare(self, obj1: Any, obj2: Any):
        return obj1 > obj2

    def equal(self, obj1: Any, obj2: Any):
        return obj1 == obj2