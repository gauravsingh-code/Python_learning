import numpy as np

# nums = list(range(10))
# print(type(nums))
# square = [x **2 for x in nums]
# print(nums)

# nums2 = list(range(1_00_0000))
# print(nums2)

# arr = np.arange(10)
# print(type(arr))
# print(arr)
# squares = arr ** 2
# print(squares)

# arr = np.array([1,2,3])
# print(type(arr) , " " , arr)

# matrix = np.array([[1, 2, 3], [4, 5, 6]])
# print(type(matrix), "  -> " )
# print(matrix)

# print(matrix[0][5])

# zero = np.zeros((2, 3)) 
# print(zero)

# ones = np.ones((2, 1))
# print(ones)

# full = np.full((2, 2), 7)   
# print(full)

# arr = np.array([1,2,3,4,5], ndmin = 5)
# # arr = np.array([[1, 2, 3, 4], [5, 6, 7, 8]])
# print(arr)
# print("shape of array : ", arr.shape)


# arr = np.array([1, 2, 3, 4,])
# newarr = arr.reshape(4, 3)
# print(newarr)

# arr = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
# newarr = arr.reshape(2, 3, 2)
# print(newarr)


# arr = np.array([[1, 2, 3], [4, 5, 6], [90,100,67]])
# newarr = arr.reshape(-1)
# print(newarr)

# arr = np.array([[[1, 2], [9, 10]], [[5, 6], [7, 8]]])
# print(arr.shape)
# for x in arr :
#     for y in x :
#         for z in y :
#             print(z)

# for x in np.nditer(arr):
#     print(x)

# for idx, x in np.ndenumerate(arr):
#     print(idx, x)

arr = np.array([[3, 2, 4], [5, 0, 1]])
arr = np.array([True, False, True])
print(np.sort(arr))