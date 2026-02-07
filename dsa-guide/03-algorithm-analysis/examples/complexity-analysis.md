# Complexity Analysis — Worked Examples

> Step-by-step analysis of code fragments to determine their time and space complexity.

---

## Example 1: Simple Loop

```python
def sum_array(arr):
    total = 0           # O(1)
    for x in arr:       # Executes n times
        total += x      # O(1) per iteration
    return total        # O(1)
```

**Analysis:**
- Assignment: 1 operation
- Loop body: 1 operation × n iterations = n operations
- Return: 1 operation
- **Total: T(n) = n + 2 = Θ(n)**
- **Space: O(1)** auxiliary (only `total` and `x`)

---

## Example 2: Nested Loops

```python
def print_pairs(arr):
    n = len(arr)
    for i in range(n):          # n iterations
        for j in range(i+1, n): # (n-1) + (n-2) + ... + 1 + 0 iterations
            print(arr[i], arr[j])
```

**Analysis:**

Inner loop executes: $(n-1) + (n-2) + \cdots + 1 + 0 = \frac{n(n-1)}{2}$ times.

$$T(n) = \frac{n(n-1)}{2} = \frac{n^2 - n}{2} = \Theta(n^2)$$

**Space: O(1)** auxiliary.

---

## Example 3: Logarithmic Loop

```python
def binary_search(arr, target):
    low, high = 0, len(arr) - 1
    while low <= high:            # How many iterations?
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1
```

**Analysis:**

Each iteration halves the search space: $n \to n/2 \to n/4 \to \cdots \to 1$.

Number of iterations: $\lfloor \log_2 n \rfloor + 1$.

**T(n) = Θ(log n)**, **Space: O(1)**.

---

## Example 4: Dependent Loops

```python
def mystery(n):
    count = 0
    i = 1
    while i < n:       # How many times?
        j = 0
        while j < i:   # i iterations
            count += 1
            j += 1
        i *= 2          # i doubles each outer iteration
```

**Analysis:**

Outer loop: i takes values 1, 2, 4, 8, ..., up to n. That's ⌊log₂ n⌋ + 1 iterations.

Inner loop executes i times for each outer iteration.

$$T(n) = 1 + 2 + 4 + 8 + \cdots + 2^{\lfloor \log_2 n \rfloor} = 2^{\lfloor \log_2 n \rfloor + 1} - 1 \approx 2n - 1 = \Theta(n)$$

⚠️ **Pitfall:** This looks like it might be $O(n \log n)$ because of nested loops, but the geometric sum converges to $O(n)$. Always compute the actual sum — don't just multiply loop bounds.

---

## Example 5: Recursive Function

```python
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)
```

**Recurrence:** $T(n) = T(n-1) + T(n-2) + O(1)$

**Solution:** $T(n) = \Theta(\phi^n)$ where $\phi = \frac{1+\sqrt{5}}{2} \approx 1.618$ (the golden ratio).

This is exponential! The naïve recursive Fibonacci is extremely inefficient.

**Space:** $O(n)$ due to the call stack depth (maximum depth is $n$).

```
Call tree for fibonacci(5):
                        fib(5)
                      /        \
                 fib(4)         fib(3)
                /     \        /     \
           fib(3)   fib(2)  fib(2)  fib(1)
           /    \    /   \   /   \
       fib(2) fib(1) fib(1) fib(0) fib(1) fib(0)
       /   \
   fib(1) fib(0)

Total calls: 15 (many redundant!)
```

💡 **Insight:** Dynamic programming (Section 10) eliminates this redundancy by storing computed values, reducing to $O(n)$ time.

---

## Example 6: Amortized — Multiple Complexity Behaviors

```python
class DynamicArray:
    def __init__(self):
        self.data = [None] * 1
        self.size = 0
        self.capacity = 1
    
    def append(self, item):
        if self.size == self.capacity:
            self._resize(2 * self.capacity)  # O(n) — rare
        self.data[self.size] = item           # O(1) — common
        self.size += 1
    
    def _resize(self, new_capacity):
        new_data = [None] * new_capacity
        for i in range(self.size):
            new_data[i] = self.data[i]
        self.data = new_data
        self.capacity = new_capacity
```

**Per-operation analysis:**
- Most appends: O(1) 
- Resize appends: O(n)

**Amortized analysis (n appends):**

Resizes occur at sizes 1, 2, 4, 8, ..., totaling $1 + 2 + 4 + \cdots + n = 2n - 1$ copy operations.

$$\text{Total cost} = n \text{ (inserts)} + (2n - 1) \text{ (copies)} = 3n - 1$$

$$\text{Amortized cost per append} = \frac{3n - 1}{n} \approx 3 = O(1)$$

---

## Summary Table

| Code Pattern | Complexity | Key Insight |
|---|---|---|
| Single loop over n | O(n) | Linear scan |
| Nested loops (dependent) | O(n²) | Triangular sum |
| Loop with halving | O(log n) | Search space halves |
| Loop with doubling inner | O(n) | Geometric series converges |
| Naïve recursion (Fibonacci) | O(φⁿ) | Exponential blowup from redundancy |
| Dynamic array append | O(1) amortized | Rare expensive ops averaged out |
