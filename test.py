from sorting_array import insertion_sort, selection_sort, bubble_sort, quick_sort, quick_sort_r, merge_sort, \
    merge_sort_r, radix_sort, count_sort, shell_sort, heap_sort

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("insertion ", insertion_sort(my_list))

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("selction ", selection_sort(my_list))

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("bubble ", bubble_sort(my_list))

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("quick ", quick_sort(my_list))

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("quick r", quick_sort_r(my_list, 0, len(my_list) - 1))

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("merge  ", merge_sort(my_list))

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("merge r", merge_sort_r(my_list, 0, len(my_list) - 1))

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("radix ", radix_sort(my_list))

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("count ", count_sort(my_list))

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("shell ", shell_sort(my_list, [2, 1]))

my_list = [5, 6, 9, 1, 4, 98, 0, 5]
print("before ", my_list)
print("heap ", heap_sort(my_list))