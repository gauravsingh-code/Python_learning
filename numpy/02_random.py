from numpy import random
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# x = random.rand()
# print(x)

# x = random.randint(100, size=(5))
# print(x)

# x = random.choice([45, 34,45,23,34])
# print(x)


# x = random.choice([3, 5, 7, 9], size=(3, 5))
# print(x)
# x = random.choice([3, 5, 7, 9], p=[0.1, 0.3, 0.6, 0.0], size=(100))
# print(x)

# x = random.choice([3, 5, 7, 9], p=[0.1, 0.3, 0.6, 1.0], size=(3, 5))
# print(x)

# arr = np.array([34,56,223,2,12])
# print(arr)
# random.shuffle(arr)
# print(arr) 

# print(random.permutation(arr))

# x = random.normal(size=(2,3))
# print(x)

# x = random.normal(loc = 1, scale = 2, size=(2,3))
# print(x)

# plt.hist(x, bins = 30, density=True, edgecolor ="black")
# plt.title("Normal Distri (loc = 1, scale = 2)")
# plt.xlabel("Value")
# plt.ylabel("Frequency")
# plt.show()

# sns.kdeplot(x.flatten())
# plt.show()

# data = [-2.0, -0.5, 0.2, 0.4, 0.8, 1.0, 1.1, 1.3, 1.6, 2.0, 2.8, 4.0]
# plt.hist(data, bins = 6, density=True, edgecolor="black")
# plt.show()

# x = random.binomial(n=10, p=0.5, size=10)
# print(x)

# sns.displot(x)
# plt.show()


# ------UFunc ------------------
x = [1,2,3,4]
y = [5,6,7,8]
z=[]

# for i,j in zip(x,y):
#     z.append(i+j)
# print(z)

z = np.add(x,y)
print(z)