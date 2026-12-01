# NumPy: The 20% That Matters 80% of the Time

The parts of NumPy that show up in almost all data and ML code. Each section has:

- **Concept**: what it is and why you need it
- **Example**: code with the output in comments
- **🔧 Under the hood**: how NumPy actually does it (only where it helps you understand behaviour or avoid bugs)

```python
import numpy as np   # always imported as np
```

---

## Table of Contents

0. [Why NumPy exists](#0-why-numpy-exists)
1. [Creating arrays](#1-creating-arrays)
2. [Array attributes: dtype, shape and strides](#2-array-attributes-dtype-shape-and-strides)
3. [Indexing and slicing (views vs copies)](#3-indexing-and-slicing)
4. [Boolean masking and fancy indexing](#4-boolean-masking-filtering-data)
5. [Vectorized operations and ufuncs](#5-vectorized-operations)
6. [Broadcasting](#6-broadcasting-operations-on-different-shapes)
7. [Aggregations and `axis`](#7-aggregations-and-the-axis-argument)
8. [Reshaping](#8-reshaping)
9. [Combining and splitting](#9-combining-and-splitting-arrays)
10. [Everyday utility functions](#10-everyday-utility-functions)
11. [Random numbers](#11-random-numbers-modern-api)
12. [Linear algebra](#12-linear-algebra-essentials)
13. [Missing values (NaN)](#13-handling-missing-values-nan)
14. [Common mistakes](#14-common-mistakes)
15. [Mini-project](#15-mini-project-everything-together)
16. [Practice exercises](#16-practice-exercises)
17. [Cheat sheet](#17-cheat-sheet)

---

## 0. Why NumPy exists

Python lists are flexible, but they're slow for maths. A NumPy array stores values of one type in a single block of memory, and its operations run in compiled C.

```python
nums = list(range(1_000_000))
squares = [x ** 2 for x in nums]   # Python loop: slow

arr = np.arange(1_000_000)
squares = arr ** 2                 # one vectorized operation: ~50–100x faster
```

> **Core idea:** with NumPy you don't write loops. You write operations on whole arrays. This is called **vectorization**.

### 🔧 Under the hood: list vs ndarray in memory

```
Python list [1, 2, 3]
┌─────────┐
│ ptr ────┼──► PyLong object (28 bytes: refcount, type ptr, size, value=1)
│ ptr ────┼──► PyLong object (28 bytes: ... value=2)
│ ptr ────┼──► PyLong object (28 bytes: ... value=3)
└─────────┘
  each element = 8-byte pointer + ~28-byte object, scattered around memory

NumPy array np.array([1, 2, 3], dtype=int64)
┌────────────────────────────────────────┐
│ 00..01 │ 00..02 │ 00..03 │              raw data buffer: 3 × 8 bytes, side by side
└────────────────────────────────────────┘
  + one small header: dtype=int64, shape=(3,), strides=(8,)
```

Why the NumPy version is fast:

| Python loop `x ** 2` for each x | NumPy `arr ** 2` |
|---|---|
| Interpreter executes bytecode per element | One function call into C |
| Checks the type of each object ("is this an int? a float?") | Type checked **once**, from `dtype` |
| Follows a pointer to a scattered object | Reads the next 8 bytes, which is CPU-cache friendly |
| Allocates a new Python object for each result | Writes raw numbers into one pre-allocated buffer |
| No SIMD | Uses SIMD CPU instructions (processes 4–8 numbers per instruction) |

```python
import sys
sys.getsizeof(1)                          # 28  bytes for ONE Python int
np.arange(1_000_000).nbytes               # 8_000_000 bytes (8 per element)
sys.getsizeof(list(range(1_000_000)))     # ~8 MB just for the pointers, plus 28 MB of int objects
```

---

## 1. Creating arrays

```python
np.array([1, 2, 3])                 # from a list  -> [1 2 3]
np.array([[1, 2, 3], [4, 5, 6]])    # 2D (matrix)

np.zeros((2, 3))        # [[0. 0. 0.]
                        #  [0. 0. 0.]]
np.ones(3)              # [1. 1. 1.]
np.full((2, 2), 7)      # [[7 7]
                        #  [7 7]]
np.eye(3)               # 3x3 identity matrix
np.empty((2, 2))        # uninitialised: whatever garbage is in memory (fastest)

np.arange(0, 10, 2)     # like range(): [0 2 4 6 8]       (stop is excluded)
np.linspace(0, 1, 5)    # 5 evenly spaced: [0. 0.25 0.5 0.75 1.]  (stop is included)

np.zeros_like(some_arr) # same shape and dtype as some_arr, filled with 0
```

Rule of thumb: use `arange` when you know the **step** and `linspace` when you know **how many points** you want.

### 🔧 Under the hood

- `np.zeros` asks the operating system for memory that is already zeroed (`calloc`), so even very large zero arrays are cheap to create.
- `np.empty` just allocates and skips filling. Use it only if you'll overwrite every value.
- `np.array(list)` has to **walk the whole Python list**, inspect each object to choose a dtype, then copy each value into the buffer. That's why you convert **once** rather than repeatedly.
- `arange` with float steps can give surprising lengths because of floating-point rounding (`np.arange(0, 1, 0.1)` might give 10 or 11 elements in edge cases). `linspace` avoids this, so prefer it for floats.

---

## 2. Array attributes: dtype, shape and strides

```python
a = np.array([[1, 2, 3],
              [4, 5, 6]])

a.shape     # (2, 3)  -> 2 rows, 3 columns   ← the most important attribute
a.ndim      # 2       -> number of dimensions
a.size      # 6       -> total elements
a.dtype     # int64   -> type of every element
a.itemsize  # 8       -> bytes per element
a.nbytes    # 48      -> total bytes of data (size × itemsize)
a.strides   # (24, 8) -> see below
```

**dtype**: all elements share one type, and NumPy picks the "widest" type it needs:

```python
np.array([1, 2, 3]).dtype      # int64
np.array([1, 2.5]).dtype       # float64  (the int was upcast)
np.array([1, 'a'])             # ['1' 'a'], everything became a string (<U21)
np.array([1, 2], dtype=np.float32)   # choose explicitly (saves memory, common in deep learning)

a.astype(float)                # convert (always returns a NEW array)
```

> 💡 Most NumPy bugs are **shape bugs**. When something breaks, `print(x.shape)` first.

### 🔧 Under the hood: an ndarray is a buffer plus a "how to read it" header

Every ndarray is two things:

1. **A data buffer**: one flat, 1D block of raw bytes.
2. **Metadata** that says how to interpret those bytes:
   - `dtype`: how many bytes make one element, and what kind (int, float, ...)
   - `shape`: the logical dimensions
   - `strides`: **how many bytes to jump** to move one step along each axis

```python
a = np.arange(12).reshape(3, 4)     # int64 → 8 bytes per element
# logical view:            memory (flat buffer):
# [[ 0  1  2  3]           [0][1][2][3][4][5][6][7][8][9][10][11]
#  [ 4  5  6  7]
#  [ 8  9 10 11]]

a.strides    # (32, 8)
# move 1 row    → skip 32 bytes (4 elements × 8 bytes)
# move 1 column → skip  8 bytes (1 element)
```

**The address formula** NumPy uses for `a[i, j]`:

```
address = start_of_buffer + i * strides[0] + j * strides[1]
a[2, 1] → 0 + 2*32 + 1*8 = 72 bytes in → element #9 → value 9 ✓
```

Keep this formula in mind. **Views, reshape, transpose and broadcasting are all explained by changing `shape`/`strides` without touching the data.**

**dtype upcasting** follows a fixed hierarchy: `bool → int → float → complex → string/object`. If one element needs a "higher" type, everything is converted to it, because the buffer must have one fixed element size.

---

## 3. Indexing and slicing

### 1D: works like Python lists

```python
a = np.array([10, 20, 30, 40, 50])
a[0]      # 10
a[-1]     # 50
a[1:4]    # [20 30 40]
a[::2]    # [10 30 50]
a[::-1]   # [50 40 30 20 10]
```

### 2D: `arr[row, col]`, separated by a comma

```python
m = np.arange(1, 13).reshape(3, 4)
# [[ 1  2  3  4]
#  [ 5  6  7  8]
#  [ 9 10 11 12]]

m[1, 2]      # 7               row 1, col 2
m[0]         # [1 2 3 4]       whole row 0
m[:, 1]      # [ 2  6 10]      whole column 1  ← very common
m[:2, 1:3]   # [[2 3]
             #  [6 7]]         sub-matrix
m[:, -1]     # [ 4  8 12]      last column
```

In ML code: `X = data[:, :-1]` (features = all columns except the last), `y = data[:, -1]` (label = the last column).

> `m[1, 2]` and `m[1][2]` give the same result, but `m[1][2]` first creates a temporary row and then indexes it. `m[1, 2]` is one operation, so prefer it.

### ⚠️ Slices are views, not copies

```python
a = np.array([10, 20, 30, 40, 50])
b = a[1:4]
b[0] = 999
print(a)        # [ 10 999  30  40  50]   ← the original changed!

c = a[1:4].copy()   # use .copy() when you need an independent array
```

### 🔧 Under the hood: why slicing makes a view

A slice can always be described as **"start somewhere, then jump a fixed number of bytes"**. So NumPy builds a new header pointing into the **same buffer**:

```python
a = np.arange(10)          # strides (8,)
b = a[2:8:2]               # [2 4 6]

# b's header: start = a's buffer + 2*8 bytes, shape=(3,), strides=(16,)
# NO data copied. Slicing is O(1) even for a 1 GB array.

b.base is a                # True  → b borrows a's memory
np.shares_memory(a, b)     # True
a[::-1].strides            # (-8,) → negative stride: walk backwards!
```

```
buffer:   [0][1][2][3][4][5][6][7][8][9]
b reads:         ^     ^     ^          start=+16 bytes, step=16 bytes
```

So writing to `b[0]` writes to byte offset 16 of the shared buffer, which **is** `a[2]`.

**Why do it this way?** Speed and memory. Python lists copy on slicing; NumPy is designed for huge arrays where copying would be expensive.

**How to tell if you have a view:** `x.base is not None` → it's a view of something.

---

## 4. Boolean masking: filtering data

A comparison returns an array of True/False values, and you can use that array as an index.

```python
scores = np.array([45, 82, 67, 91, 38, 74])

mask = scores >= 60
print(mask)          # [False  True  True  True False  True]
scores[mask]         # [82 67 91 74]
scores[scores >= 60] # same thing in one line
```

**Combining conditions:** use `&` (and), `|` (or) and `~` (not), and **always add parentheses**:

```python
scores[(scores >= 60) & (scores < 90)]   # [82 67 74]
scores[(scores < 40) | (scores > 90)]    # [91 38]
scores[~(scores >= 60)]                  # [45 38]
```

**Counting and assigning with masks:**

```python
(scores >= 60).sum()     # 4    -> True counts as 1, so this counts the passes
(scores >= 60).mean()    # 0.666... -> fraction that passed

scores[scores < 40] = 40 # replace values in place
```

### Fancy indexing: pick positions with a list

```python
scores = np.array([45, 82, 67, 91, 38, 74])
scores[[0, 2, 4]]        # [45 67 38]
scores[[0, 0, 1]]        # [45 45 82]  ← repeats allowed
```

### 🔧 Under the hood

**Why parentheses?** In Python, `&` binds **more tightly** than `>=`.
`scores >= 60 & scores < 90` is parsed as `scores >= (60 & scores) < 90`, which is wrong. The parentheses force the comparisons to happen first.

**Why `&` and not `and`?** Python's `and` calls `bool(x)` on the whole array. NumPy refuses because "is `[True, False]` true?" is ambiguous, so you get `ValueError: truth value ... is ambiguous`. `&` is overloaded by NumPy to work **element by element**.

**Why masks and fancy indexing return copies (unlike slices):**
the selected elements (e.g. positions 1, 2, 3, 5) have **no fixed stride** between them, so they can't be described by "start + fixed jump". NumPy must allocate a new buffer and copy the chosen values into it.

```
slice  a[1:6:2] → positions 1,3,5 → fixed step  → VIEW
mask / [1,2,3,5]                  → irregular   → COPY
```

**But `scores[mask] = 40` modifies the original.** Why? Assignment uses a different Python hook (`__setitem__`), which writes directly into the original buffer at those positions. No intermediate array is created.

**Bools are 1 byte** (`np.bool_`), stored as 0/1. That's why `.sum()` counts the Trues and `.mean()` gives a fraction.

---

## 5. Vectorized operations

Arithmetic works **element by element** with no loop:

```python
a = np.array([1, 2, 3, 4])
b = np.array([10, 20, 30, 40])

a + b      # [11 22 33 44]
a * b      # [ 10  40  90 160]   ← element-wise, NOT matrix multiplication
b / a      # [10. 10. 10. 10.]   ← / always gives float
b // a     # [10 10 10 10]       ← floor division keeps int
a ** 2     # [ 1  4  9 16]
a * 10     # [10 20 30 40]
a > 2      # [False False  True  True]
```

**Universal functions (ufuncs)** apply a maths function to every element:

```python
np.sqrt(a)      # [1.   1.414 1.732 2.  ]
np.exp(a)       # e^x
np.log(a)       # natural log
np.abs(-a)      # [1 2 3 4]
np.round(np.array([1.234, 5.678]), 1)   # [1.2 5.7]
np.maximum(a, 2)   # element-wise max: [2 2 3 4]  (≠ np.max, which reduces!)
```

> Mental rule: if you're writing `for i in range(len(arr))` over a NumPy array, there's usually a vectorized way to do it.

### 🔧 Under the hood: what a ufunc is

`a + b` is really `np.add(a, b)`, a **ufunc** (universal function). When called it:

1. **Resolves dtypes**: int64 + int64 → int64; int64 + float64 → float64 (chooses the C loop to use).
2. **Broadcasts shapes** (section 6) and allocates the output buffer **once**.
3. **Runs a tight C loop** (often SIMD-vectorized) over raw memory:
   ```c
   for (i = 0; i < n; i++) out[i] = a[i] + b[i];   // roughly
   ```

**Temporary arrays:** `y = a * 2 + b * 3` creates temporaries: `t1 = a*2`, `t2 = b*3`, then `y = t1 + t2`. Fine for most code. For huge arrays you can reuse memory:

```python
np.multiply(a, 2, out=a)   # write result into a, no new allocation
a *= 2                     # same idea: in-place operators reuse the buffer
```

Note that `a = a * 2` allocates a **new** array, while `a *= 2` modifies the **existing** one (and any views of it).

---

## 6. Broadcasting: operations on different shapes

Broadcasting lets NumPy combine arrays of **different shapes** without copying data.

**The rule:** compare the shapes **from the right**. Two dimensions are compatible if they're **equal**, or if **one of them is 1**. A dimension of 1 gets "stretched" to match. Missing dimensions on the left count as 1.

```python
m = np.arange(1, 13).reshape(3, 4)    # shape (3, 4)
row = np.array([100, 200, 300, 400])  # shape    (4,)

m + row
# [[101 202 303 404]
#  [105 206 307 408]
#  [109 210 311 412]]     ← row is added to EVERY row
```

```
m    : (3, 4)
row  :    (4,)  → treated as (1, 4)
         ↓  ↓
result: (3, 4)   (4==4 ✓, 1 stretched to 3 ✓)
```

**The scalar case:** `a * 10`. The scalar has shape `()`, which is stretched to everything.

**The real-world example, feature normalization:**

```python
X = np.array([[1, 200],
              [2, 300],
              [3, 400]])          # 3 samples, 2 features (very different scales)

mean = X.mean(axis=0)   # [  2. 300.]           shape (2,)
std  = X.std(axis=0)    # [ 0.816  81.65]       shape (2,)

X_norm = (X - mean) / std          # (3,2) with (2,) → broadcasts per column
# [[-1.2247 -1.2247]
#  [ 0.      0.    ]
#  [ 1.2247  1.2247]]
```

**Column-wise broadcasting** needs shape `(n, 1)`:

```python
col = np.arange(3)[:, None]   # shape (3, 1)
col * np.arange(4)            # (3,1) * (4,) → (3,4)
# [[0 0 0 0]
#  [0 1 2 3]
#  [0 2 4 6]]
```

**When it fails:**

```python
m + np.array([1, 2, 3])   # (3,4) + (3,)
# ValueError: operands could not be broadcast together with shapes (3,4) (3,)
# right-most dims: 4 vs 3 → not equal, neither is 1 ✗
# Fix: reshape to (3,1)  →  m + np.array([1, 2, 3])[:, None]
```

### 🔧 Under the hood: broadcasting = stride 0

NumPy **never actually copies** the smaller array to stretch it. It uses a stride of **0** along the stretched axis, which means "move one step along this axis → jump 0 bytes → read the same value again".

```python
row = np.array([100, 200, 300, 400])
stretched = np.broadcast_to(row, (3, 4))
stretched.strides     # (0, 8)   ← row-stride is 0!
stretched.base is row # True     ← no new data
```

```
buffer of row: [100][200][300][400]
stretched[0, :] → reads bytes 0..31
stretched[1, :] → 1*0 + ... → reads bytes 0..31 again
stretched[2, :] → 2*0 + ... → reads bytes 0..31 again
```

So `(1_000_000, 100) + (100,)` uses only 100 extra numbers of memory for the "stretched" operand. Only the **output** gets a full-size buffer.

**Pitfall:** broadcasting can *silently* create huge outputs:

```python
a = np.arange(3)          # (3,)
b = np.arange(3)[:, None] # (3,1)
(a + b).shape             # (3, 3)   ← you probably wanted (3,)
```

---

## 7. Aggregations and the `axis` argument

```python
m = np.arange(1, 13).reshape(3, 4)
# [[ 1  2  3  4]
#  [ 5  6  7  8]
#  [ 9 10 11 12]]

m.sum()          # 78                 everything
m.sum(axis=0)    # [15 18 21 24]      down the rows → one value per COLUMN
m.sum(axis=1)    # [10 26 42]         across the columns → one value per ROW
m.mean(axis=1)   # [ 2.5  6.5 10.5]
m.max(), m.min(), m.std()
```

### 🧠 How to remember `axis`

> **`axis` is the dimension that disappears.**
> `m.shape = (3, 4)`
> - `axis=0` collapses the 3 → result shape `(4,)`, one value per column
> - `axis=1` collapses the 4 → result shape `(3,)`, one value per row

```
axis=0 (collapse rows ↓)          axis=1 (collapse columns →)
 1   2   3   4                     1  2  3  4  → 10
 5   6   7   8                     5  6  7  8  → 26
 9  10  11  12                     9 10 11 12  → 42
 ↓   ↓   ↓   ↓
15  18  21  24
```

In ML, rows are samples and columns are features, so `axis=0` gives you **per-feature** statistics.

**argmax/argmin:** the *index* of the max or min, not the value:

```python
probs = np.array([0.1, 0.7, 0.2])
probs.argmax()          # 1   ← "which class did the model predict?"
m.argmax()              # 11  ← index in the FLATTENED array
m.argmax(axis=1)        # [3 3 3] → the column index of the max in each row
np.unravel_index(11, m.shape)   # (2, 3) → convert flat index to (row, col)
```

**keepdims=True:** keeps the collapsed axis as size 1, so the result broadcasts back cleanly:

```python
m.sum(axis=1).shape                  # (3,)
m.sum(axis=1, keepdims=True).shape   # (3, 1)

row_sums = m.sum(axis=1, keepdims=True)
m / row_sums                         # (3,4)/(3,1) ✓ each row now sums to 1
m / m.sum(axis=1)                    # (3,4)/(3,) ✗ ValueError (4 vs 3)
```

Others worth knowing: `np.cumsum`, `np.median`, `np.percentile(a, 90)`, `np.prod`.

### 🔧 Under the hood

A reduction like `sum` is a ufunc applied **repeatedly** along one axis: `np.sum(x, axis=0)` is literally `np.add.reduce(x, axis=0)`.

```python
np.add.reduce(m, axis=0)       # [15 18 21 24]  same as m.sum(axis=0)
np.add.accumulate([1, 2, 3])   # [1 3 6]        same as cumsum
np.maximum.reduce(m, axis=1)   # [ 4  8 12]     same as m.max(axis=1)
```

**Float sums are accurate** because NumPy uses **pairwise summation** (adds in a tree, not left to right), which keeps rounding error small even for millions of floats.

**Memory direction matters a little:** in a C-ordered (row-major) array, values in a row sit next to each other, so walking **along** a row is cache-friendly. NumPy reorders loops internally to make both axes efficient, but it's why `.T` on huge arrays can make later operations slower.

---

## 8. Reshaping

```python
a = np.arange(12)          # shape (12,)

a.reshape(3, 4)            # (3, 4)
a.reshape(2, -1)           # (2, 6)   -1 means "work this dimension out for me"
a.reshape(-1, 1)           # (12, 1)  column vector ← scikit-learn often wants 2D X
a.reshape(1, -1)           # (1, 12)  row vector
```
The total size must stay the same: `a.reshape(5, 3)` fails because 12 ≠ 15.

```python
m = a.reshape(3, 4)
m.T                 # transpose → shape (4, 3)
m.ravel()           # flatten to 1D (a view when possible)
m.flatten()         # flatten to 1D (always a copy)

v = np.array([1, 2, 3])            # (3,)
v[:, np.newaxis]                   # (3, 1)   np.newaxis is the same as None
v[np.newaxis, :]                   # (1, 3)
np.expand_dims(v, axis=0)          # (1, 3)
np.squeeze(np.zeros((1, 3, 1)))    # (3,)   removes all size-1 dims
```

### ⚠️ The three "vector" shapes

| Shape | What it is |
|---|---|
| `(3,)` | 1D array, neither a row nor a column |
| `(1, 3)` | 2D row vector |
| `(3, 1)` | 2D column vector |

`(3,) + (3,1)` broadcasts to `(3,3)`, which is almost never what you meant. This is a very common silent bug.

### 🔧 Under the hood: reshape and transpose just rewrite the header

**Reshape** of a contiguous array only changes `shape` and `strides`. The buffer stays untouched:

```python
a = np.arange(12)        # shape (12,),  strides (8,)
r = a.reshape(3, 4)      # shape (3, 4), strides (32, 8)
r.base is a              # True → view, O(1), no copy
```

**Transpose swaps the strides.** No data moves:

```python
r.strides     # (32, 8)
r.T.strides   # (8, 32)   ← "next row" is now 8 bytes away, "next col" 32 bytes
r.T.base is a # True  (.base always points to the array that OWNS the memory, not the immediate parent)
np.shares_memory(r, r.T)  # True
```

```
buffer: [0][1][2][3][4][5][6][7][8][9][10][11]
r   [0,1] → +8   → 1          r.T [0,1] → +32 → 4
r   [1,0] → +32  → 4          r.T [1,0] → +8  → 1
```

**Memory order: C vs F.** `r` is **C-contiguous** (row-major: rows are stored one after another). `r.T` is **F-contiguous** (column-major, Fortran style).

```python
r.flags['C_CONTIGUOUS']     # True
r.T.flags['C_CONTIGUOUS']   # False
r.T.flags['F_CONTIGUOUS']   # True
```

**When reshape must copy:** if the new shape can't be expressed with fixed strides over the existing buffer (for example, flattening a transposed array row by row), NumPy silently **copies**:

```python
r.T.ravel()          # [0 4 8 1 5 9 2 6 10 3 7 11]: order differs from the buffer → COPY
r.ravel().base is a  # True  (contiguous → view)
```

That's the difference between `ravel` (view if possible, copy if needed) and `flatten` (always copy).

**`np.newaxis` / `None`** inserts an axis of size 1, which is just an extra entry in shape/strides (stride value doesn't matter for size 1). It's free.

---

## 9. Combining and splitting arrays

```python
a = np.array([[1, 2], [3, 4]])
b = np.array([[5, 6]])

np.concatenate([a, b], axis=0)   # stack as new rows
# [[1 2]
#  [3 4]
#  [5 6]]
np.vstack([a, b])                # same thing (vertical)
np.hstack([a, a])                # side by side → [[1 2 1 2] [3 4 3 4]]
```

`np.stack` **creates a new axis**, while `concatenate` joins along an existing one:

```python
x = np.array([1, 2, 3])
y = np.array([4, 5, 6])
np.stack([x, y])           # shape (2, 3)  [[1 2 3] [4 5 6]]
np.stack([x, y], axis=1)   # shape (3, 2)  [[1 4] [2 5] [3 6]]  ← pairs (x, y)
np.column_stack([x, y])    # same as above
```

**Splitting:**

```python
np.split(np.arange(10), [3, 7])
# [array([0, 1, 2]), array([3, 4, 5, 6]), array([7, 8, 9])]   ← cuts at index 3 and 7
np.array_split(np.arange(10), 3)   # 3 nearly-equal parts (sizes 4, 3, 3)
```

### 🔧 Under the hood

- **Concatenate/stack always copy.** Two separate buffers can't be "joined" without allocating a new buffer big enough for both.
  → Don't concatenate inside a loop (that's O(n²) copying). Collect the pieces in a list and concatenate **once**.
- **Split returns views.** Each piece is just a slice of the original buffer, so it's cheap, but modifying a piece modifies the original.

---

## 10. Everyday utility functions

```python
scores = np.array([45, 82, 67, 91, 38, 74])

# np.where(condition, if_true, if_false): a vectorized if/else
np.where(scores >= 60, "pass", "fail")
# ['fail' 'pass' 'pass' 'pass' 'fail' 'pass']
np.where(scores >= 60)        # with only a condition → indices: (array([1, 2, 3, 5]),)

np.clip(scores, 50, 90)       # cap values: [50 82 67 90 50 74]

np.sort(scores)               # [38 45 67 74 82 91]   (returns a copy)
scores.sort()                 # sorts IN PLACE, returns None
np.argsort(scores)            # indices that WOULD sort it
np.argsort(scores)[::-1][:3]  # indices of the top-3 scores

labels = np.array(["cat", "dog", "cat", "bird", "cat"])
np.unique(labels)                       # ['bird' 'cat' 'dog']
np.unique(labels, return_counts=True)   # (['bird' 'cat' 'dog'], [1 3 1])

np.any(scores > 90)    # True
np.all(scores > 30)    # True
np.isin(labels, ["cat", "bird"])   # [ True False  True  True  True]
```

Using `argsort` on the unsorted array `[45, 82, 67, 91, 38, 74]`:

```python
s = np.array([45, 82, 67, 91, 38, 74])
np.argsort(s)                 # [4 0 2 5 1 3]
np.argsort(s)[::-1][:3]       # [3 1 5]  → scores 91, 82, 74
```

### 🔧 Under the hood

- **`np.where(cond, x, y)` evaluates BOTH `x` and `y` fully**, then picks from them. So `np.where(a != 0, 1 / a, 0)` still computes `1/0` and emits a warning. It's still correct, because the bad values get discarded.
- **`argsort` is the key to "sort one array by another"**: compute the order once, then apply it to many arrays with fancy indexing: `names[order]`, `ages[order]`.
- **`np.unique` sorts internally** (O(n log n)). That's why its output is always sorted.
- **Top-k without fully sorting:** `np.argpartition(s, -3)[-3:]` is O(n) instead of O(n log n). It's useful on big arrays (the k results are unordered).

---

## 11. Random numbers (modern API)

```python
rng = np.random.default_rng(42)   # seed → reproducible results

rng.random(3)                      # 3 floats in [0, 1)
rng.integers(1, 7, size=5)         # 5 dice rolls (7 is excluded)
rng.normal(0, 1, size=(2, 3))      # 2x3 from a normal distribution (mean 0, std 1)
rng.choice(["a", "b", "c"], size=2, replace=False)
rng.permutation(10)                # shuffled 0..9
```

**Real use: a train/test split from scratch:**

```python
X = rng.normal(size=(100, 3))
idx = rng.permutation(len(X))     # shuffled indices
train_idx, test_idx = idx[:80], idx[80:]
X_train, X_test = X[train_idx], X[test_idx]   # fancy indexing (copies)
```

> You'll see the older `np.random.seed()` / `np.random.rand()` in tutorials. It still works, but prefer `default_rng` in new code.

### 🔧 Under the hood

- Computers can't make true randomness, so they use a **pseudo-random number generator (PRNG)**: a deterministic algorithm that produces a sequence which *looks* random. The **seed** is its starting state, so the same seed always gives the same sequence (essential for reproducible ML experiments).
- `default_rng` uses **PCG64**: fast, with good statistical quality.
- The old `np.random.seed()` sets **one hidden global state** (Mersenne Twister) shared by your whole program. Any library that also calls `np.random` changes your sequence. A `Generator` object (`rng`) is **independent**: you pass it around explicitly, so nothing else interferes.

---

## 12. Linear algebra essentials

```python
A = np.array([[1, 2], [3, 4]])
B = np.array([[5, 6], [7, 8]])

A * B      # element-wise:     [[ 5 12] [21 32]]
A @ B      # MATRIX multiply:  [[19 22] [43 50]]   ← @ is the one ML uses
```

How `A @ B` gets `[[19 22] [43 50]]`: each output cell is **row of A · column of B**:

```
[1 2] · [5 7] = 1*5 + 2*7 = 19      [1 2] · [6 8] = 1*6 + 2*8 = 22
[3 4] · [5 7] = 3*5 + 4*7 = 43      [3 4] · [6 8] = 3*6 + 4*8 = 50
```

**Shape rule for `@`:** `(m, n) @ (n, p) → (m, p)`. The inner dimensions must match.

```python
# A linear model, the heart of ML:
rng = np.random.default_rng(0)
X = rng.normal(size=(100, 3))   # 100 samples, 3 features
w = np.array([0.5, -1.0, 2.0])  # 3 weights
b = 0.1
y_pred = X @ w + b              # (100,3) @ (3,) → (100,)  then broadcast + b

v = np.array([3, 4])
v @ v                    # 25    dot product
np.linalg.norm(v)        # 5.0   length of the vector (√(3²+4²))
np.linalg.inv(A)         # matrix inverse
np.linalg.solve(A, [1, 2])  # solve Ax = b (use this rather than inv(A) @ b)
```

### 🔧 Under the hood

- `@` calls `np.matmul`, which hands the work to **BLAS** (Basic Linear Algebra Subprograms), a highly optimised C/Fortran library (OpenBLAS or Intel MKL). It uses multiple CPU cores, cache blocking and SIMD. That's why a 1000×1000 matmul takes milliseconds.
- Check which BLAS you have: `np.show_config()`.
- **Why `solve` beats `inv`:** `solve` uses LU decomposition directly. It's faster and **more numerically accurate**. Computing an explicit inverse amplifies rounding errors.
- A 1D array in `@` is treated as a row or column automatically, depending on its position, and the extra axis is removed from the result.

---

## 13. Handling missing values (NaN)

```python
a = np.array([1, np.nan, 3])

a.mean()            # nan   ← one NaN poisons the whole result
np.nanmean(a)       # 2.0   ← nan-aware versions: nansum, nanmax, nanstd...
np.isnan(a)         # [False  True False]
a[~np.isnan(a)]     # [1. 3.]          drop NaNs
np.nan_to_num(a)    # [1. 0. 3.]       replace NaN with 0

np.nan == np.nan    # False! So always use np.isnan()
```

### 🔧 Under the hood

- **NaN ("Not a Number") is a special bit pattern defined by the IEEE 754 floating-point standard**, the same standard your CPU uses. It's produced by things like `0/0`, `inf - inf` and `sqrt(-1)`.
- The standard says **any arithmetic with NaN gives NaN** (that's why it "poisons" sums and means), and **NaN is not equal to anything, including itself**. That's why `==` fails and you need `np.isnan`.
- **Integers have no NaN bit pattern.** Every int64 bit pattern is a valid number. So an int array **cannot hold NaN**, and inserting one forces the array to float. (pandas works around this with special nullable types.)
- `np.inf` / `-np.inf` are also special IEEE values: `1/0 → inf`. Check with `np.isinf`, or `np.isfinite` for "neither NaN nor inf".

---

## 14. Common mistakes

```python
# 1. `and`/`or` instead of & and |
scores[(scores > 50) and (scores < 90)]
# ValueError: The truth value of an array ... is ambiguous
# ✓ scores[(scores > 50) & (scores < 90)]

# 2. Integer dtype silently truncates
a = np.array([1, 2, 3])
a[0] = 9.7
print(a)                # [9 2 3]   ← .7 lost!
a /= 2                  # UFuncTypeError: can't cast float to int in-place
# ✓ a = a.astype(float) first

# 3. Comparing floats with ==
0.1 + 0.2 == 0.3                  # False
np.isclose(0.1 + 0.2, 0.3)        # True  (np.allclose for whole arrays)

# 4. Growing arrays in a loop
# ✗ arr = np.append(arr, x)  inside a loop  → O(n²)
# ✓ collect in a Python list, then np.array(list) once at the end

# 5. Forgetting views (section 3) → modifying data you didn't mean to

# 6. Integer overflow with small dtypes (wraps around silently!)
np.array([200], dtype=np.uint8) + np.uint8(100)   # [44]  (300 - 256)
```

### 🔧 Why each happens

| Mistake | Underlying reason |
|---|---|
| `and`/`or` | Python calls `bool()` on the whole array; NumPy can't reduce many bools to one, so it raises |
| Truncation `9.7 → 9` | The buffer has fixed 8-byte **int** slots; there's no room for a fractional part, so the value is cast to fit |
| `a /= 2` error | In-place means "write into the existing int buffer", but `/` produces floats; NumPy refuses the unsafe cast |
| `0.1 + 0.2 != 0.3` | 0.1 has no exact binary representation (like 1/3 in decimal); tiny rounding errors appear |
| `np.append` slowness | Arrays have a **fixed-size buffer**. Appending means allocate a new, bigger buffer and copy everything, **every time**. Python lists over-allocate spare room, so `list.append` is fast |
| Overflow | Fixed-width integers keep only the low bits: uint8 holds 0–255, so 300 mod 256 = 44. Python ints never overflow; NumPy ints do |

---

## 15. Mini-project: everything together

```python
# 5 students × 3 subjects (Maths, Science, English)
scores = np.array([[78, 85, 62],
                   [92, 88, 95],
                   [45, 60, 52],
                   [67, 72, 80],
                   [88, 91, 70]])

student_avg = scores.mean(axis=1)        # [75.   91.67 52.33 73.   83.  ]
subject_avg = scores.mean(axis=0)        # [74.  79.2 71.8]

best_student = student_avg.argmax()      # 1
np.where(student_avg >= 60, "pass", "fail")
# ['pass' 'pass' 'fail' 'pass' 'pass']

failed_any = (scores < 60).any(axis=1)   # [False False  True False False]

# "Curve" each subject so its top score becomes 100 (broadcasting!)
bonus = 100 - scores.max(axis=0)         # [8 9 5]
curved = np.clip(scores + bonus, 0, 100) # (5,3) + (3,) → per-column bonus

# Normalize each subject (z-score)
z = (scores - scores.mean(axis=0)) / scores.std(axis=0)

# Rank students best → worst
ranking = np.argsort(student_avg)[::-1]  # [1 4 0 3 2]
```

Concepts used: `axis` reductions (7), `argmax`/`argsort` (7, 10), `np.where` (10), boolean masks + `any` (4), broadcasting (6), `clip` (10).

---

## 16. Practice exercises

1. Create a 5×5 matrix of the numbers 1–25. Pull out the middle 3×3 block, then the diagonal (hint: `np.diag`).
2. Using `rng.integers(0, 100, size=20)`, replace every value below 50 with 0, without a loop.
3. For a `(6, 4)` random matrix, subtract each **row's** mean from that row. (Watch the shapes. You'll need `keepdims` or `[:, None]`.)
4. Given `probs` of shape `(4, 3)` (4 samples, 3 classes), get the predicted class of each sample and the accuracy against `y_true = np.array([0, 2, 1, 2])`.
5. Write `softmax(x)` for a 2D array, row-wise: `exp(x) / sum of exp(x)` per row.
6. **Under-the-hood check:** for `a = np.arange(24).reshape(2, 3, 4)`, predict `a.strides`, `a.T.strides` and `a[:, ::2, :].strides` *before* running them.

Recommended order: shapes and indexing → masking → axis → broadcasting.

---

## 17. Cheat sheet

| Task | Code |
|---|---|
| Create | `np.array`, `zeros`, `ones`, `full`, `arange`, `linspace`, `eye` |
| Inspect | `.shape`, `.dtype`, `.ndim`, `.size`, `.strides` |
| Convert type | `.astype(float)` |
| Select | `a[i, j]`, `a[:, j]`, `a[mask]`, `a[[i1, i2]]` |
| Filter / replace | `a[a > 0]`, `a[a < 0] = 0`, `np.where(c, x, y)` |
| Element-wise maths | `+ - * / **`, `np.sqrt`, `np.exp`, `np.log`, `np.abs` |
| Reduce | `sum`, `mean`, `std`, `min`, `max`, `argmax` with `axis=`, `keepdims=` |
| Reshape | `reshape(r, -1)`, `.T`, `ravel`, `[:, None]`, `squeeze` |
| Combine | `concatenate`, `vstack`, `hstack`, `stack` |
| Sort / count | `sort`, `argsort`, `unique(return_counts=True)` |
| Random | `rng = np.random.default_rng(seed)` → `random`, `integers`, `normal`, `permutation` |
| Linear algebra | `A @ B`, `np.linalg.norm`, `np.linalg.solve` |
| NaN | `np.isnan`, `np.nanmean`, `np.nan_to_num` |
| Copy safely | `.copy()` |

### View or copy?

| Operation | Result |
|---|---|
| Basic slice `a[1:5]`, `a[::2]`, `a[:, 0]` | **View** |
| `reshape`, `.T`, `ravel` (when contiguous), `None`/`newaxis`, `broadcast_to`, `split` | **View** |
| Boolean mask `a[a > 0]`, fancy `a[[0, 2]]` | **Copy** |
| `flatten`, `astype`, `copy`, `concatenate`, `stack`, arithmetic results | **Copy** |

> One idea explains most of NumPy's behaviour: **an array is a flat buffer plus `dtype`/`shape`/`strides`.** If an operation can be expressed by changing only the header, it's a free **view**. If it can't, NumPy must **copy**.
