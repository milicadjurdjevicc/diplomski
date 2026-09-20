from sorting_array import (InsetionSort, SelectionSort, BubbleSort, QuickSort,
                           QuickSortRecursive, MergeSort, MergeSortRecursive,
                           RadixSort, CountSort, ShellSort, HeapSort)

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("insertion ", InsetionSort(my_list).sort())

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("selection ", SelectionSort(my_list).sort())

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("bubble ", BubbleSort(my_list).sort())

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("quick ", QuickSort(my_list).sort())

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("quick r", QuickSortRecursive(my_list).sort())

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("merge  ", MergeSort(my_list).sort())

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("merge r", MergeSortRecursive(my_list).sort())

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("radix ", RadixSort(my_list).sort())

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("count ", CountSort(my_list).sort())

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("shell ", ShellSort(my_list, [2, 1]).sort())

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("heap ", HeapSort(my_list).sort())
