from abc import ABC, abstractmethod
from math import floor


def _validate(key, capacity):
    """Validate an integer key and a positive integer table capacity."""
    if not isinstance(key, int):
        raise TypeError('Hash keys must be integers')
    if not isinstance(capacity, int) or capacity <= 0:
        raise ValueError('Hash capacity must be a positive integer')


class HashFunction(ABC):
    """
    An abstract interface for mapping integer keys to table indices.
    """
    @abstractmethod
    def hash(self, key: int, hash_capacity: int) -> int:
        """
        Calculate a table index for the integer key.

        Args:
            key (int): The integer key to hash.
            hash_capacity (int): The positive number of table slots.

        Returns:
            int: An index from zero through hash_capacity - 1.

        Raises:
            TypeError: If key is not an integer.
            ValueError: If hash_capacity is not a positive integer.
        """
        pass

    def _validate(self, key):
        """
        Validate an integer key and positive table capacity.

        Args:
            key (int): The key to validate.
            capacity (int): Number of table slots.

        Raises:
            TypeError: If key is not an integer.
            ValueError: If capacity is not a positive integer.
        """
        if not isinstance(key, int):
            raise TypeError('Hash keys must be integers')
        if not isinstance(self.capacity, int) or self.capacity <= 0:
            raise ValueError('Hash capacity must be a positive integer')


class DivisionHashFunction(HashFunction):
    """
    A hash function using (mul_number * key + add_number) modulo capacity.

    Attributes:
        add_number (int): Offset added to the scaled key.
        mul_number (int): Multiplier applied to the key.
    """
    def __init__(self, add_number: int = 0, mul_number: int = 1):
        """
        Initialize the hash function parameters.

        Args:
            add_number (int): Offset to add. Defaults to zero.
            mul_number (int): Key multiplier. Defaults to one.

        Raises:
            TypeError: If either coefficient is not an integer.
        """
        if not isinstance(add_number, int) or not isinstance(mul_number, int):
            raise TypeError('Division hash coefficients must be integers')
        self.add_number = add_number
        self.mul_number = mul_number

    def hash(self, key: int, hash_capacity: int) -> int:
        """
        Calculate a table index for the integer key.

        Args:
            key (int): The integer key to hash.
            hash_capacity (int): The positive number of table slots.

        Returns:
            int: An index from zero through hash_capacity - 1.

        Raises:
            TypeError: If key is not an integer.
            ValueError: If hash_capacity is not a positive integer.
        """
        _validate(key, hash_capacity)
        return (self.mul_number * key + self.add_number) % hash_capacity


class MultiplicativeHashFunction(HashFunction):
    """
    A hash function using the fractional part of key * c.

    Compute floor(hash_capacity * (c * key - floor(c * key))).
    Floating-point multiplication may lose precision for large keys.

    Attributes:
        c (float): Multiplication constant strictly between zero and one.
    """
    def __init__(self, c: float):
        """
        Initialize the hash function parameters.

        Args:
            c (float): Multiplication constant, with 0 < c < 1.

        Raises:
            ValueError: If c is outside the open interval (0, 1).
        """
        if not 0 < c < 1:
            raise ValueError('Multiplication constant must be between 0 and 1')
        self.c = c

    def hash(self, key: int, hash_capacity: int) -> int:
        """
        Calculate a table index for the integer key.

        Args:
            key (int): The integer key to hash.
            hash_capacity (int): The positive number of table slots.

        Returns:
            int: An index from zero through hash_capacity - 1.

        Raises:
            TypeError: If key is not an integer.
            ValueError: If hash_capacity is not a positive integer.
        """
        _validate(key, hash_capacity)
        product = self.c * key
        fractional_part = product - floor(product)
        return floor(hash_capacity * fractional_part)


class MeanSquareHashFunction(HashFunction):
    """
    A hash function extracting the central decimal digits of the squared key.
    """
    def hash(self, key: int, hash_capacity: int) -> int:
        """
        Calculate a table index for the integer key.

        Args:
            key (int): The integer key to hash.
            hash_capacity (int): The positive number of table slots.

        Returns:
            int: An index from zero through hash_capacity - 1.

        Raises:
            TypeError: If key is not an integer.
            ValueError: If hash_capacity is not a positive integer.
        """
        _validate(key, hash_capacity)
        width = len(str(hash_capacity - 1))
        digits = str(key * key).zfill(width)
        start = (len(digits) - width) // 2
        return int(digits[start:start + width]) % hash_capacity


class ConstructionHashFunction(HashFunction):
    """
    A hash function summing decimal groups of the absolute key.

    Attributes:
        group_length (int): Number of decimal digits in each group.
    """
    def __init__(self, group_length: int):
        """
        Initialize the hash function parameters.

        Args:
            group_length (int): Positive number of digits per decimal group.

        Raises:
            ValueError: If group_length is not a positive integer.
        """
        if not isinstance(group_length, int) or group_length <= 0:
            raise ValueError('Group length must be a positive integer')
        self.group_length = group_length

    def hash(self, key: int, hash_capacity: int) -> int:
        """
        Calculate a table index for the integer key.

        Args:
            key (int): The integer key to hash.
            hash_capacity (int): The positive number of table slots.

        Returns:
            int: An index from zero through hash_capacity - 1.

        Raises:
            TypeError: If key is not an integer.
            ValueError: If hash_capacity is not a positive integer.
        """
        _validate(key, hash_capacity)
        remaining, total = abs(key), 0
        base = 10 ** self.group_length
        while remaining:
            group = remaining % base
            remaining = remaining // base
            total += group
        return total % hash_capacity


class BaseConversionHashFunction(HashFunction):
    """
    A hash function evaluating initial-base digits in a different base.

    Digits are polynomial coefficients, so final_base can be smaller than
    init_base. Both bases can exceed ten.

    Attributes:
        init_base (int): Base used to extract digits from the absolute key.
        final_base (int): Base used to evaluate the extracted digits.
    """
    def __init__(self, init_base: int, final_base: int):
        """
        Initialize the hash function parameters.

        Args:
            init_base (int): Base in which to extract key digits.
            final_base (int): Base in which to evaluate the digits.

        Raises:
            ValueError: If either base is not an integer of at least two.
        """
        if any(not isinstance(base, int) or base < 2 for base in (init_base, final_base)):
            raise ValueError('Bases must be integers of at least two')
        self.init_base = init_base
        self.final_base = final_base

    def hash(self, key: int, hash_capacity: int) -> int:
        """
        Calculate a table index for the integer key.

        Args:
            key (int): The integer key to hash.
            hash_capacity (int): The positive number of table slots.

        Returns:
            int: An index from zero through hash_capacity - 1.

        Raises:
            TypeError: If key is not an integer.
            ValueError: If hash_capacity is not a positive integer.
        """
        _validate(key, hash_capacity)
        remaining, result, place = abs(key), 0, 1
        while remaining:
            digit = remaining % self.init_base
            remaining = remaining // self.init_base
            result = (result + digit * place) % hash_capacity
            place = place * self.final_base % hash_capacity
        return result
