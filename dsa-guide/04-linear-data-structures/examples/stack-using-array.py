"""
Stack Using Array — Implementation and Applications
=====================================================

Purpose:
    Implement a stack using a dynamic array, then demonstrate classic
    stack applications: balanced parentheses, postfix evaluation,
    and monotonic stack.

Key Concepts:
    - LIFO (Last-In, First-Out) principle
    - All operations O(1) (amortized for dynamic array backend)
    - Stack as the backbone of function calls, undo systems, and parsing

Expected Output:
    Stack operations traced, then three applications demonstrated.
"""


class Stack:
    """
    Stack implemented using Python list (dynamic array).
    
    All operations are O(1) amortized:
      push:    append to end — O(1) amortized
      pop:     remove from end — O(1)
      peek:    read last element — O(1)
      is_empty: check length — O(1)
    """
    
    def __init__(self):
        self._data = []
    
    def push(self, item):
        """Add item to the top of the stack."""
        self._data.append(item)
    
    def pop(self):
        """Remove and return the top item. Raises IndexError if empty."""
        if self.is_empty():
            raise IndexError("Pop from empty stack")
        return self._data.pop()
    
    def peek(self):
        """Return the top item without removing it."""
        if self.is_empty():
            raise IndexError("Peek at empty stack")
        return self._data[-1]
    
    def is_empty(self):
        """Check if stack is empty."""
        return len(self._data) == 0
    
    def __len__(self):
        return len(self._data)
    
    def __repr__(self):
        if self.is_empty():
            return "Stack: [empty]"
        items = ", ".join(str(x) for x in self._data)
        return f"Stack: [{items}] ← top"


# ══════════════════════════════════════════════════════════════
# APPLICATION 1: Balanced Parentheses
# ══════════════════════════════════════════════════════════════

def is_balanced(expression):
    """
    Check if parentheses/brackets/braces are balanced.
    
    Algorithm:
    1. Push every opening bracket onto the stack
    2. For each closing bracket, check if it matches the top
    3. At the end, the stack should be empty
    
    Time: O(n), Space: O(n)
    """
    stack = Stack()
    matching = {')': '(', ']': '[', '}': '{'}
    
    for i, char in enumerate(expression):
        if char in '([{':
            stack.push(char)
        elif char in ')]}':
            if stack.is_empty():
                return False, f"Unmatched '{char}' at position {i}"
            top = stack.pop()
            if top != matching[char]:
                return False, f"'{char}' at position {i} doesn't match '{top}'"
    
    if not stack.is_empty():
        return False, f"Unclosed '{stack.peek()}' — {len(stack)} unmatched opener(s)"
    
    return True, "Balanced"


# ══════════════════════════════════════════════════════════════
# APPLICATION 2: Postfix Expression Evaluation
# ══════════════════════════════════════════════════════════════

def evaluate_postfix(expression):
    """
    Evaluate a postfix (Reverse Polish Notation) expression.
    
    Algorithm:
    1. For each token:
       - If operand: push onto stack
       - If operator: pop two operands, apply operator, push result
    2. Final answer is the only element on the stack
    
    Example: "3 4 + 2 *" = (3 + 4) * 2 = 14
    
    Time: O(n), Space: O(n)
    """
    stack = Stack()
    operators = {'+', '-', '*', '/'}
    steps = []
    
    tokens = expression.split()
    
    for token in tokens:
        if token in operators:
            b = stack.pop()  # Second operand (popped first!)
            a = stack.pop()  # First operand
            
            if token == '+':
                result = a + b
            elif token == '-':
                result = a - b
            elif token == '*':
                result = a * b
            elif token == '/':
                result = a / b
            
            stack.push(result)
            steps.append(f"    {a} {token} {b} = {result}  → stack: {stack._data}")
        else:
            stack.push(float(token))
            steps.append(f"    push {token}  → stack: {stack._data}")
    
    return stack.pop(), steps


# ══════════════════════════════════════════════════════════════
# APPLICATION 3: Monotonic Stack — Next Greater Element
# ══════════════════════════════════════════════════════════════

def next_greater_element(arr):
    """
    For each element, find the next element that is greater.
    
    Brute force: O(n²) — for each element, scan right
    Monotonic stack: O(n) — maintain a decreasing stack
    
    Algorithm:
    1. Traverse right to left
    2. Pop elements ≤ current (they can't be "next greater" for anyone)
    3. Top of stack is the answer (or -1 if empty)
    4. Push current element
    
    Time: O(n) — each element pushed and popped at most once
    Space: O(n)
    """
    n = len(arr)
    result = [-1] * n
    stack = Stack()
    
    # Process from right to left
    for i in range(n - 1, -1, -1):
        # Pop elements that are not greater than arr[i]
        while not stack.is_empty() and stack.peek() <= arr[i]:
            stack.pop()
        
        # Top of stack is next greater element (or -1 if empty)
        if not stack.is_empty():
            result[i] = stack.peek()
        
        stack.push(arr[i])
    
    return result


def main():
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  Stack — Implementation and Applications                 ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")

    # ── Basic Operations ──
    print("Basic Stack Operations")
    print("─" * 50)
    s = Stack()
    for val in [10, 20, 30, 40]:
        s.push(val)
        print(f"  push({val}):  {s}")
    
    print(f"  peek():   {s.peek()}")
    print(f"  pop():    {s.pop()},  stack: {s}")
    print(f"  pop():    {s.pop()},  stack: {s}")
    print(f"  len:      {len(s)}")

    # ── Application 1: Balanced Parentheses ──
    print(f"\n\nApplication 1: Balanced Parentheses")
    print("─" * 50)
    test_cases = [
        "(())()",
        "{[()]}",
        "((())",
        "{[(])}",
        "",
        "((()))[{}]",
        ")()",
    ]
    for expr in test_cases:
        balanced, msg = is_balanced(expr)
        status = "✓" if balanced else "✗"
        display = f'"{expr}"' if expr else '""'
        print(f"  {status} {display:20s} → {msg}")

    # ── Application 2: Postfix Evaluation ──
    print(f"\n\nApplication 2: Postfix Expression Evaluation")
    print("─" * 50)
    expressions = [
        ("3 4 +",         "3 + 4"),
        ("3 4 + 2 *",     "(3 + 4) × 2"),
        ("5 1 2 + 4 * + 3 -", "5 + (1+2)×4 - 3"),
    ]
    for postfix, infix in expressions:
        result, steps = evaluate_postfix(postfix)
        print(f"\n  Postfix: {postfix}")
        print(f"  Infix:   {infix}")
        print(f"  Steps:")
        for step in steps:
            print(step)
        print(f"  Result:  {result}")

    # ── Application 3: Next Greater Element ──
    print(f"\n\nApplication 3: Next Greater Element (Monotonic Stack)")
    print("─" * 50)
    arr = [4, 5, 2, 10, 8]
    result = next_greater_element(arr)
    print(f"  Array:          {arr}")
    print(f"  Next greater:   {result}")
    print(f"\n  Explanation:")
    for i, (val, nge) in enumerate(zip(arr, result)):
        if nge == -1:
            print(f"    arr[{i}]={val}: no greater element to the right")
        else:
            print(f"    arr[{i}]={val}: next greater = {nge}")
    
    print(f"\n  Time: O(n) — each element pushed and popped at most once")
    print(f"  This is a key technique for problems involving 'next larger/smaller'")


if __name__ == "__main__":
    main()
