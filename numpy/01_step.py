import numpy as np

nums = list(range(10))
print(type(nums))
square = [x **2 for x in nums]
print(nums)

# nums2 = list(range(1_00_0000))
# print(nums2)

arr = np.arange(10)
print(type(arr))
print(arr)
squares = arr ** 2
print(squares)

arr = np.array([1,2,3])
print(type(arr) , " " , arr)

matrix = np.array([[1, 2, 3], [4, 5, 6]])
print(type(matrix), "  -> " )
print(matrix)

# print(matrix[0][5])

zero = np.zeros((2, 3)) 
print(zero)

ones = np.ones((2, 1))
print(ones)

full = np.full((2, 2), 7)   
print(full)
