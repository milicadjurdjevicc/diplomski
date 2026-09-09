from typing import Any, Optional, Union

class LinkedListNode:
    """
    A node in a singly-linked list.

    Attributes:
        info (Any): The data stored in the node.
        next (Optional[LinkedListNode]): Reference to the next node in the list.
    """
    def __init__(self, info: Any, next: Optional['LinkedListNode'] = None):
        """
        Initialize a new singly-linked list node.

        Args:
            info (Any): The data to store in the node.
            next (Optional[LinkedListNode]): The next node in the list, if any.
        """
        self.info = info
        self.next = next

    def __str__(self) -> str:
        """
        Return the string representation of the node's data.

        Returns:
            str: The string form of the node's info.
        """
        return str(self.info)

class LinkedList:
    """
    A simple singly-linked list.

    Attributes:
        head (Optional[LinkedListNode]): The first node in the list, or None if empty.
    """

    def __init__(self, head: Optional[LinkedListNode] = None) -> None:
        """
        Initialize a new LinkedList.

        Args:
            head (Optional[LinkedListNode]): The initial head node of the list.
        """
        self.head = head

    def __str__(self) -> str:
        """
        Return a string representation of the list elements.

        Returns:
            str: Elements joined by ' -> ' from head to tail.
        """
        temp = self.head
        parts: list[str] = []
        while temp is not None:
            parts.append(str(temp.info))
            temp = temp.next
        return ' -> '.join(parts)

    def is_empty(self) -> bool:
        """
        Check whether the list is empty.

        Returns:
            bool: True if the list has no nodes, False otherwise.
        """
        return self.head is None

    def size(self) -> int:
        """
        Get the number of nodes in the list.

        Returns:
            int: The count of nodes.
        """
        temp = self.head
        count = 0
        while temp is not None:
            count += 1
            temp = temp.next
        return count

    def add_to_front(self, info: Any) -> None:
        """
        Insert a new node at the front of the list.

        Args:
            info (Any): The data for the new node.
        """
        node = LinkedListNode(info, self.head)
        self.head = node

    def add_to_back(self, info: Any) -> None:
        """
        Insert a new node at the end of the list.

        Args:
            info (Any): The data for the new node.
        """
        node = LinkedListNode(info)
        if self.is_empty():
            self.head = node
            return
        temp = self.head
        while temp.next is not None:
            temp = temp.next
        temp.next = node

    def add_to_position(self, info: Any, position: int) -> None:
        """
        Insert a new node at a given index in the list.

        Args:
            info (Any): The data for the new node.
            position (int): Zero-based index where the node should be inserted.

        Raises:
            IndexError: If position is out of range (negative or greater than list size).
        """
        size = self.size()
        if position < 0 or position > size:
            raise IndexError("Position out of range.")
        if position == 0:
            self.add_to_front(info)
            return
        prev = None
        temp = self.head
        for _ in range(position):
            prev = temp
            temp = temp.next
        node = LinkedListNode(info, temp)

        prev.next = node

    def get(self, index: int) -> LinkedListNode:
        """
        Retrieve the node at a specified index.

        Args:
            index (int): Zero-based index of the node to retrieve.

        Returns:
            LinkedListNode: The node at the given index.

        Raises:
            IndexError: If index is out of range.
        """
        if index < 0 or index >= self.size():
            raise IndexError("Index out of range.")
        temp = self.head
        for _ in range(index):
            temp = temp.next

        return temp

    def contains(self, data: Any) -> bool:
        """
        Check if the list contains a node with the given data.

        Args:
            data (Any): The data to search for.

        Returns:
            bool: True if an element equals data, False otherwise.
        """
        temp = self.head
        while temp is not None:
            if temp.info == data:
                return True
            temp = temp.next
        return False

    def clear(self) -> None:
        """
        Remove all nodes from the list.
        """
        self.head = None

    def reverse(self) -> None:
        """
        Reverse the list in place.
        """
        prev: Optional[LinkedListNode] = None
        temp = self.head
        while temp is not None:
            next_node = temp.next
            temp.next = prev
            prev = temp
            temp = next_node
        self.head = prev

class DoublyLinkedListNode:
    """
    A node in a doubly-linked list.

    Attributes:
        info (Any): The data stored in the node.
        next (Optional[DoublyLinkedListNode]): Reference to the next node.
        prev (Optional[DoublyLinkedListNode]): Reference to the previous node.
    """
    def __init__(self, info: Any, next: Optional['DoublyLinkedListNode'] = None, prev: Optional['DoublyLinkedListNode'] = None):
        """
        Initialize a new doubly-linked list node.

        Args:
            info (Any): The data to store in the node.
            next (Optional[DoublyLinkedListNode]): The next node, if any.
            prev (Optional[DoublyLinkedListNode]): The previous node, if any.
        """
        self.info = info
        self.next = next
        self.prev = prev

    def __str__(self) -> str:
        """
        Return the string representation of the node's data.

        Returns:
            str: The string form of the node's info.
        """
        return str(self.info)

class DoublyLinkedList:
    """
    A doubly-linked list where each node points to both its predecessor and successor.

    Attributes:
        head (Optional[DoublyLinkedListNode]): The first node in the list.
    """
    def __init__(self, head: Optional[DoublyLinkedListNode] = None):
        """
        Initialize a new DoublyLinkedList.

        Args:
            head (Optional[DoublyLinkedListNode]): The initial head node of the list.
        """
        self.head = head

    def __str__(self) -> str:
        """
        Return a string representation of the list elements from head to tail.

        Returns:
            str: Elements joined by ' -> '.
        """
        temp = self.head
        parts: list[str] = []
        while temp is not None:
            parts.append(str(temp.info))
            temp = temp.next
        return ' -> '.join(parts)

    def is_empty(self) -> bool:
        """
        Check whether the list is empty.

        Returns:
            bool: True if no nodes, False otherwise.
        """
        return self.head is None

    def size(self) -> int:
        """
        Count the nodes in the list.

        Returns:
            int: The number of nodes.
        """
        temp = self.head
        count = 0
        while temp is not None:
            count += 1
            temp = temp.next
        return count

    def add_to_front(self, info: Any) -> None:
        """
        Insert a new node at the front of the list.

        Args:
            info (Any): The data for the new node.
        """
        node = DoublyLinkedListNode(info, self.head, None)
        if self.head is not None:
            self.head.prev = node
        self.head = node

    def add_to_back(self, info: Any) -> None:
        """
        Insert a new node at the end of the list.

        Args:
            info (Any): The data for the new node.
        """
        node = DoublyLinkedListNode(info)
        if self.is_empty():
            self.head = node
            return
        temp = self.head
        while temp.next is not None:
            temp = temp.next
        temp.next = node
        node.prev = temp

    def add_to_position(self, info: Any, position: int) -> None:
        """
        Insert a new node at a given index in the list.

        Args:
            info (Any): The data for the new node.
            position (int): Zero-based index for insertion.

        Raises:
            IndexError: If position is out of range.
        """
        size = self.size()
        if position < 0 or position > size:
            raise IndexError("Position out of range.")
        if position == 0:
            self.add_to_front(info)
            return
        prev = None
        temp = self.head
        for _ in range(position):
            prev = temp
            temp = temp.next  # type: ignore
        node = DoublyLinkedListNode(info, temp, prev)
        # type: ignore
        prev.next = node
        if temp:
            temp.prev = node

    def get(self, index: int) -> DoublyLinkedListNode:
        """
        Retrieve the node at a specified index.

        Args:
            index (int): Zero-based index of the node.

        Returns:
            DoublyLinkedListNode: The node at the given index.

        Raises:
            IndexError: If index is out of range.
        """
        if index < 0 or index >= self.size():
            raise IndexError("Index out of range.")
        temp = self.head
        for _ in range(index):
            temp = temp.next  # type: ignore
        # type: ignore
        return temp

    def contains(self, data: Any) -> bool:
        """
        Check if the list contains a node with the given data.

        Args:
            data (Any): The data to search for.

        Returns:
            bool: True if data is found, False otherwise.
        """
        temp = self.head
        while temp is not None:
            if temp.info == data:
                return True
            temp = temp.next
        return False

    def clear(self) -> None:
        """
        Remove all nodes from the list.
        """
        self.head = None

    def reverse(self) -> None:
        """
        Reverse the list in place.
        """
        prev: Optional[DoublyLinkedListNode] = None
        temp = self.head
        while temp is not None:
            next_node = temp.next
            temp.next = prev
            if prev is not None:
                prev.prev = temp
            prev = temp
            temp = next_node
        self.head = prev

def create_linked_list() -> LinkedList:
    """
    Create a new empty singly-linked list.

    Returns:
        LinkedList: An empty linked list instance.
    """
    return LinkedList()


def create_linked_list_node(info: Any, next: Optional[LinkedListNode] = None) -> LinkedListNode:
    """
    Create a new singly-linked list node.

    Args:
        info (Any): The data for the node.
        next (Optional[LinkedListNode]): The next node reference.

    Returns:
        LinkedListNode: The created node.
    """
    return LinkedListNode(info, next)


def create_doubly_linked_list() -> DoublyLinkedList:
    """
    Create a new empty doubly-linked list.

    Returns:
        DoublyLinkedList: An empty doubly-linked list instance.
    """
    return DoublyLinkedList()


def create_doubly_linked_list_node(info: Any, next: Optional[DoublyLinkedListNode] = None, prev: Optional[DoublyLinkedListNode] = None) -> DoublyLinkedListNode:
    """
    Create a new doubly-linked list node.

    Args:
        info (Any): The data for the node.
        next (Optional[DoublyLinkedListNode]): The next node reference.
        prev (Optional[DoublyLinkedListNode]): The previous node reference.

    Returns:
        DoublyLinkedListNode: The created node.
    """
    return DoublyLinkedListNode(info, next, prev)


def linked_list_is_empty(list: Union[LinkedList, DoublyLinkedList]) -> bool:
    """
    Check if a linked list (singly or doubly) is empty.

    Args:
        list (Union[LinkedList, DoublyLinkedList]): The list to inspect.

    Returns:
        bool: True if the list is empty, False otherwise.
    """
    return list.is_empty()


def linked_list_size(list: Union[LinkedList, DoublyLinkedList]) -> int:
    """
    Get the number of elements in a linked list (singly or doubly).

    Args:
        list (Union[LinkedList, DoublyLinkedList]): The list to inspect.

    Returns:
        int: The size of the list.
    """
    return list.size()


def add_to_front(list: Union[LinkedList, DoublyLinkedList], info: Any) -> None:
    """
    Insert an element at the front of a linked list.

    Args:
        list (Union[LinkedList, DoublyLinkedList]): The list to modify.
        info (Any): The data for the new node.
    """
    list.add_to_front(info)


def add_to_back(list: Union[LinkedList, DoublyLinkedList], info: Any) -> None:
    """
    Insert an element at the end of a linked list.

    Args:
        list (Union[LinkedList, DoublyLinkedList]): The list to modify.
        info (Any): The data for the new node.
    """
    list.add_to_back(info)


def add_to_position(list: Union[LinkedList, DoublyLinkedList], info: Any, position: int) -> None:
    """
    Insert an element at a given index in a linked list.

    Args:
        list (Union[LinkedList, DoublyLinkedList]): The list to modify.
        info (Any): The data for the new node.
        position (int): Zero-based index for insertion.

    Raises:
        IndexError: If position is out of range.
    """
    list.add_to_position(info, position)


def linked_list_get(list: Union[LinkedList, DoublyLinkedList], index: int) -> Any:
    """
    Retrieve a node from a linked list by index.

    Args:
        list (Union[LinkedList, DoublyLinkedList]): The list to inspect.
        index (int): Zero-based index of the node.

    Returns:
        Any: The node at the given index.

    Raises:
        IndexError: If index is out of range.
    """
    return list.get(index)


def contains(list: Union[LinkedList, DoublyLinkedList], info: Any) -> bool:
    """
    Check if a linked list contains a value.

    Args:
        list (Union[LinkedList, DoublyLinkedList]): The list to inspect.
        info (Any): The data to search for.

    Returns:
        bool: True if data is found, False otherwise.
    """
    return list.contains(info)


def clear(list: Union[LinkedList, DoublyLinkedList]) -> None:
    """
    Remove all elements from a linked list.

    Args:
        list (Union[LinkedList, DoublyLinkedList]): The list to modify.
    """
    list.clear()


def reverse(list: Union[LinkedList, DoublyLinkedList]) -> None:
    """
    Reverse the order of elements in a linked list.

    Args:
        list (Union[LinkedList, DoublyLinkedList]): The list to modify.
    """
    list.reverse()
