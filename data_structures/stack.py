from typing import Any, Optional

class Stack:
    """
    A simple last-in, first-out (LIFO) stack with optional capacity limit.

    Attributes:
        capacity (Optional[int]): Maximum number of elements the stack can hold; None means unlimited.
    """
    def __init__(self, capacity: Optional[int] = None):
        """
        Initialize a new Stack instance.

        Args:
            capacity (Optional[int]): Maximum number of elements the stack can hold. If None, the stack is unbounded.
        """
        self.capacity = capacity
        self._array: list[Any] = []

    def __str__(self) -> str:
        """
        Get a string representation of the stack with the top element first.

        Returns:
            str: The string form of the stack contents starting from the top.
        """
        temp = list(self._array)
        temp.reverse()
        return str(temp)

    def push(self, value: Any) -> None:
        """
        Push a value onto the top of the stack.

        Args:
            value (Any): The element to push onto the stack.

        Raises:
            OverflowError: If the stack has reached its capacity.
        """
        if self.capacity is not None and self.size() >= self.capacity:
            raise OverflowError("Stack is full")
        self._array.append(value)

    def pop(self) -> Any:
        """
        Remove and return the top element from the stack.

        Returns:
            Any: The element popped from the stack.

        Raises:
            IndexError: If the stack is empty.
        """
        if not self._array:
            raise IndexError("Stack is empty")
        return self._array.pop()

    def peek(self) -> Any:
        """
        Return the top element without removing it.

        Returns:
            Any: The element at the top of the stack.

        Raises:
            IndexError: If the stack is empty.
        """
        if not self._array:
            raise IndexError("Stack is empty")
        return self._array[-1]

    def is_empty(self) -> bool:
        """
        Check whether the stack contains any elements.

        Returns:
            bool: True if the stack is empty, False otherwise.
        """
        return not self._array

    def size(self) -> int:
        """
        Get the number of elements in the stack.

        Returns:
            int: The current size of the stack.
        """
        return len(self._array)

def create_stack() -> Stack:
    """
    Create a new unbounded stack.

    Returns:
        Stack: A new Stack instance with no capacity limit.
    """
    return Stack()


def create_stack_with_capacity(capacity: int) -> Stack:
    """
    Create a new stack with a specified capacity.

    Args:
        capacity (int): The maximum number of elements the stack can hold.

    Returns:
        Stack: A new Stack instance with the given capacity.
    """
    return Stack(capacity)


def push(stack: Stack, value: Any) -> None:
    """
    Push a value onto the top of the provided stack.

    Args:
        stack (Stack): The stack to modify.
        value (Any): The element to push.

    Raises:
        OverflowError: If the stack has reached its capacity.
    """
    stack.push(value)


def pop(stack: Stack) -> Any:
    """
    Remove and return the top element from the provided stack.

    Args:
        stack (Stack): The stack to modify.

    Returns:
        Any: The popped element.

    Raises:
        IndexError: If the stack is empty.
    """
    return stack.pop()


def stack_peek(stack: Stack) -> Any:
    """
    Return the top element of the provided stack without removing it.

    Args:
        stack (Stack): The stack to inspect.

    Returns:
        Any: The element at the top of the stack.

    Raises:
        IndexError: If the stack is empty.
    """
    return stack.peek()


def stack_is_empty(stack: Stack) -> bool:
    """
    Check if the provided stack is empty.

    Args:
        stack (Stack): The stack to inspect.

    Returns:
        bool: True if the stack is empty, False otherwise.
    """
    return stack.is_empty()


def stack_size(stack: Stack) -> int:
    """
    Get the number of elements in the provided stack.

    Args:
        stack (Stack): The stack to inspect.

    Returns:
        int: The current size of the stack.
    """
    return stack.size()
