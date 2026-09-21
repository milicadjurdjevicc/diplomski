#Посматра се хеш табела са 10 улаза, која као хеш функцију користи h(K) = K mod n,
# а за разрешавање колизије користи линеарно претраживање, а праг рехеширања је 0.7.
# У хеш табелу се убацују редом кључеви 4, 15, 19, 7, 11, 5, 8, 25.
# Након сваког уметања проверава се да ли је рехеширање потребно,
# ако јесте, позива се метода рехеширања са новим капацитетом 15.

from algorithms.hash_collision_solver import LinearProbingCollisionSolver
from algorithms.hash_function import DivisionHashFunction
from algorithms.hash_table import OpenAddressHashTable


def insert_with_rehash(keys: list[int], capacity: int,
                       rehash_threshold: float, new_capacity: int) -> OpenAddressHashTable:
    """Insert keys in order, checking the rehash threshold after each insertion.

    Use h(key) = key % capacity and linear probing with a step of one.
    Rehash once per threshold check to the supplied fixed
    new_capacity. Existing entries are reinserted in old slot order by the
    algorithms module. Store each key as its value and return the final table.
    """
    if not isinstance(new_capacity, int) or new_capacity <= 0:
        raise ValueError('New capacity must be a positive integer')
    table = OpenAddressHashTable(
        capacity,
        collisionsolver=LinearProbingCollisionSolver(),
        hashfunction=DivisionHashFunction(),
        rehash_threshold=rehash_threshold,
    )
    for key in keys:
        table.insert(key, key)
        if table.needs_rehash():
            table.rehash(new_capacity)
    return table


if __name__ == '__main__':
    table = insert_with_rehash(
        keys=[4, 15, 19, 7, 11, 5, 8, 25],
        capacity=10,
        rehash_threshold=0.7,
        new_capacity=15,
    )
