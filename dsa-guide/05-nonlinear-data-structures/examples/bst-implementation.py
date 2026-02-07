"""
Binary Search Tree (BST) — Complete Implementation
====================================================

Purpose:
    Implement a Binary Search Tree from scratch with all fundamental
    operations: insert, search, delete (all three cases), in-order
    traversal, and min/max finding.

Key Concepts:
    - BST Invariant: For every node, left subtree keys < node key < right
      subtree keys.
    - Insertion: Walk left/right based on comparison, attach at a leaf position.
    - Search: Walk left/right; O(log n) average for balanced trees.
    - Deletion has three cases:
        Case 1 — Leaf: just remove.
        Case 2 — One child: bypass the node with its child.
        Case 3 — Two children: replace with in-order successor (smallest in
                  right subtree), then delete the successor from its original
                  position.
    - In-order traversal yields keys in sorted order.

Expected Output:
    In-order traversal: [20, 30, 40, 50, 60, 70, 80]
    Search 40: True
    Search 25: False
    Minimum: 20
    Maximum: 80

    Deleting 20 (leaf)...
    In-order traversal: [30, 40, 50, 60, 70, 80]

    Deleting 30 (one child)...
    In-order traversal: [40, 50, 60, 70, 80]

    Deleting 50 (two children)...
    In-order traversal: [40, 60, 70, 80]
"""


class Node:
    """A single node in the BST.

    Attributes:
        key:   The value stored in this node.
        left:  Reference to the left child (keys < self.key).
        right: Reference to the right child (keys > self.key).
    """

    def __init__(self, key: int) -> None:
        self.key: int = key
        self.left: "Node | None" = None
        self.right: "Node | None" = None

    def __repr__(self) -> str:
        return f"Node({self.key})"


class BinarySearchTree:
    """Binary Search Tree supporting insert, search, delete, traversal,
    and min/max queries.

    All operations are O(h) where h is the height of the tree.
    For a balanced BST, h = O(log n).  For a degenerate BST, h = O(n).

    Visual example after inserting 50, 30, 70, 20, 40, 60, 80:

              50
            /    \\
          30      70
         /  \\   /  \\
        20  40  60  80
    """

    def __init__(self) -> None:
        self.root: Node | None = None

    # ------------------------------------------------------------------
    # INSERT
    # ------------------------------------------------------------------

    def insert(self, key: int) -> None:
        """Insert a key into the BST.

        Algorithm:
            1. If the tree is empty, create a root node.
            2. Otherwise, compare the key with the current node:
               - If key < current.key, go left.
               - If key > current.key, go right.
               - If key == current.key, do nothing (no duplicates).
            3. Attach a new node when a None child is reached.

        Time:  O(h) — O(log n) average, O(n) worst case.
        Space: O(h) due to recursion stack.
        """
        self.root = self._insert_recursive(self.root, key)

    def _insert_recursive(self, node: Node | None, key: int) -> Node:
        """Recursively find the correct position and insert a new node.

        Returns the (possibly new) root of the subtree.
        """
        # Base case: found the insertion point
        if node is None:
            return Node(key)

        if key < node.key:
            # Key belongs in the left subtree
            node.left = self._insert_recursive(node.left, key)
        elif key > node.key:
            # Key belongs in the right subtree
            node.right = self._insert_recursive(node.right, key)
        # else: key == node.key → duplicate, do nothing

        return node

    # ------------------------------------------------------------------
    # SEARCH
    # ------------------------------------------------------------------

    def search(self, key: int) -> bool:
        """Return True if the key exists in the BST, False otherwise.

        Algorithm:
            Starting from the root, compare the target key with the
            current node's key:
            - If equal, found it.
            - If target < current, search left subtree.
            - If target > current, search right subtree.
            - If we reach None, the key is not in the tree.

        Time:  O(h) — O(log n) average, O(n) worst case.
        Space: O(h) due to recursion (can be made O(1) iteratively).
        """
        return self._search_recursive(self.root, key)

    def _search_recursive(self, node: Node | None, key: int) -> bool:
        """Recursively search for a key in the subtree rooted at `node`."""
        if node is None:
            return False

        if key == node.key:
            return True
        elif key < node.key:
            return self._search_recursive(node.left, key)
        else:
            return self._search_recursive(node.right, key)

    def search_iterative(self, key: int) -> bool:
        """Iterative version of search — O(1) auxiliary space.

        Useful when the tree is very deep and recursion stack space
        is a concern.
        """
        current = self.root
        while current is not None:
            if key == current.key:
                return True
            elif key < current.key:
                current = current.left
            else:
                current = current.right
        return False

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------

    def delete(self, key: int) -> None:
        """Delete a key from the BST.

        Three cases:
            Case 1 — Node is a leaf (no children):
                Simply remove it by returning None to the parent.

            Case 2 — Node has one child:
                Bypass the node: return its single child to the parent.

            Case 3 — Node has two children:
                Find the in-order successor (smallest node in right subtree).
                Copy the successor's key into the current node.
                Recursively delete the successor from the right subtree.

                Why in-order successor?  It's the smallest key greater than
                the current node, so replacing with it preserves the BST
                invariant.

        Time:  O(h) — O(log n) average, O(n) worst case.
        Space: O(h) due to recursion.
        """
        self.root = self._delete_recursive(self.root, key)

    def _delete_recursive(self, node: Node | None, key: int) -> Node | None:
        """Recursively locate and delete the node with the given key.

        Returns the (possibly updated) root of the subtree.
        """
        # Base case: key not found in the tree
        if node is None:
            return None

        # Navigate to the node to delete
        if key < node.key:
            node.left = self._delete_recursive(node.left, key)
        elif key > node.key:
            node.right = self._delete_recursive(node.right, key)
        else:
            # Found the node to delete

            # Case 1 & 2: Node has zero or one child
            # If no left child, return right child (could be None for leaf)
            if node.left is None:
                return node.right

            # If no right child, return left child
            if node.right is None:
                return node.left

            # Case 3: Node has two children
            # Find the in-order successor: the leftmost node in right subtree
            #
            #       node (to delete)
            #      /    \
            #    ...    right subtree
            #           /
            #          ...
            #         /
            #       successor (leftmost, no left child)
            #
            successor = self._find_min_node(node.right)

            # Copy the successor's key into this node
            node.key = successor.key

            # Delete the successor from the right subtree
            # (successor has at most one child — a right child)
            node.right = self._delete_recursive(node.right, successor.key)

        return node

    # ------------------------------------------------------------------
    # MIN / MAX
    # ------------------------------------------------------------------

    def find_min(self) -> int | None:
        """Find the minimum key in the BST.

        The minimum is always the leftmost node: keep going left until
        there's no left child.

        Time:  O(h).
        Space: O(1).
        """
        if self.root is None:
            return None
        return self._find_min_node(self.root).key

    def _find_min_node(self, node: Node) -> Node:
        """Return the node with the minimum key in the subtree."""
        current = node
        while current.left is not None:
            current = current.left
        return current

    def find_max(self) -> int | None:
        """Find the maximum key in the BST.

        The maximum is always the rightmost node: keep going right until
        there's no right child.

        Time:  O(h).
        Space: O(1).
        """
        if self.root is None:
            return None
        current = self.root
        while current.right is not None:
            current = current.right
        return current.key

    # ------------------------------------------------------------------
    # TRAVERSALS
    # ------------------------------------------------------------------

    def inorder_traversal(self) -> list[int]:
        """Return all keys in sorted (ascending) order.

        In-order: visit Left subtree → Root → Right subtree.

        Because of the BST invariant, in-order traversal always produces
        keys in ascending order.

        Time:  O(n) — visits every node exactly once.
        Space: O(n) for the result list + O(h) for the recursion stack.
        """
        result: list[int] = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, node: Node | None, result: list[int]) -> None:
        """Recursively perform in-order traversal."""
        if node is None:
            return
        self._inorder_recursive(node.left, result)
        result.append(node.key)
        self._inorder_recursive(node.right, result)

    def preorder_traversal(self) -> list[int]:
        """Return keys in pre-order: Root → Left → Right.

        Pre-order is useful for creating a copy of the tree, since
        inserting keys in pre-order into an empty BST recreates the
        original structure.

        Time:  O(n).
        Space: O(n) + O(h).
        """
        result: list[int] = []
        self._preorder_recursive(self.root, result)
        return result

    def _preorder_recursive(self, node: Node | None, result: list[int]) -> None:
        if node is None:
            return
        result.append(node.key)
        self._preorder_recursive(node.left, result)
        self._preorder_recursive(node.right, result)

    def postorder_traversal(self) -> list[int]:
        """Return keys in post-order: Left → Right → Root.

        Post-order is useful for deleting a tree (delete children before
        the parent).

        Time:  O(n).
        Space: O(n) + O(h).
        """
        result: list[int] = []
        self._postorder_recursive(self.root, result)
        return result

    def _postorder_recursive(self, node: Node | None, result: list[int]) -> None:
        if node is None:
            return
        self._postorder_recursive(node.left, result)
        self._postorder_recursive(node.right, result)
        result.append(node.key)

    # ------------------------------------------------------------------
    # UTILITY
    # ------------------------------------------------------------------

    def height(self) -> int:
        """Return the height of the tree.

        Height = number of edges on the longest root-to-leaf path.
        An empty tree has height -1.  A single node has height 0.

        Time:  O(n).
        Space: O(h).
        """
        return self._height_recursive(self.root)

    def _height_recursive(self, node: Node | None) -> int:
        if node is None:
            return -1
        left_height = self._height_recursive(node.left)
        right_height = self._height_recursive(node.right)
        return 1 + max(left_height, right_height)

    def size(self) -> int:
        """Return the number of nodes in the tree."""
        return self._size_recursive(self.root)

    def _size_recursive(self, node: Node | None) -> int:
        if node is None:
            return 0
        return 1 + self._size_recursive(node.left) + self._size_recursive(node.right)

    def display(self, indent: int = 0) -> None:
        """Pretty-print the tree sideways (right subtree on top).

        Example output for tree with root 50:
              80
          70
              60
        50
              40
          30
              20
        """
        self._display_recursive(self.root, indent)

    def _display_recursive(self, node: Node | None, indent: int) -> None:
        if node is None:
            return
        self._display_recursive(node.right, indent + 4)
        print(" " * indent + str(node.key))
        self._display_recursive(node.left, indent + 4)


# ======================================================================
# DEMONSTRATION
# ======================================================================

def main() -> None:
    bst = BinarySearchTree()

    # ------------------------------------------------------------------
    # INSERT
    # Build the following tree:
    #
    #           50
    #         /    \
    #       30      70
    #      /  \    /  \
    #     20  40  60  80
    # ------------------------------------------------------------------
    print("=" * 60)
    print("BINARY SEARCH TREE — DEMONSTRATION")
    print("=" * 60)

    values = [50, 30, 70, 20, 40, 60, 80]
    print(f"\nInserting values: {values}")
    for v in values:
        bst.insert(v)

    print("\nTree structure (rotated 90° clockwise):")
    bst.display()

    # ------------------------------------------------------------------
    # TRAVERSAL
    # ------------------------------------------------------------------
    print(f"\nIn-order traversal: {bst.inorder_traversal()}")
    print(f"Pre-order traversal: {bst.preorder_traversal()}")
    print(f"Post-order traversal: {bst.postorder_traversal()}")

    # ------------------------------------------------------------------
    # SEARCH
    # ------------------------------------------------------------------
    print(f"\nSearch 40: {bst.search(40)}")
    print(f"Search 25: {bst.search(25)}")
    print(f"Search (iterative) 70: {bst.search_iterative(70)}")

    # ------------------------------------------------------------------
    # MIN / MAX
    # ------------------------------------------------------------------
    print(f"\nMinimum: {bst.find_min()}")
    print(f"Maximum: {bst.find_max()}")

    # ------------------------------------------------------------------
    # PROPERTIES
    # ------------------------------------------------------------------
    print(f"\nHeight: {bst.height()}")
    print(f"Size:   {bst.size()}")

    # ------------------------------------------------------------------
    # DELETE — Case 1: Leaf node (20)
    # ------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("Deleting 20 (leaf node — Case 1)...")
    print("-" * 60)
    #
    #  Before:          After:
    #       50            50
    #      /  \          /  \
    #    30    70      30    70
    #   /  \  /  \      \  /  \
    #  20  40 60 80    40 60  80
    #
    bst.delete(20)
    print(f"In-order traversal: {bst.inorder_traversal()}")
    print("Tree structure:")
    bst.display()

    # ------------------------------------------------------------------
    # DELETE — Case 2: Node with one child (30 has only right child 40)
    # ------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("Deleting 30 (one child — Case 2)...")
    print("-" * 60)
    #
    #  Before:          After:
    #       50            50
    #      /  \          /  \
    #    30    70      40    70
    #      \  /  \         /  \
    #      40 60 80       60  80
    #
    bst.delete(30)
    print(f"In-order traversal: {bst.inorder_traversal()}")
    print("Tree structure:")
    bst.display()

    # ------------------------------------------------------------------
    # DELETE — Case 3: Node with two children (50)
    # ------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("Deleting 50 (two children — Case 3)...")
    print("-" * 60)
    #
    #  Before:          After (in-order successor 60 replaces 50):
    #       50            60
    #      /  \          /  \
    #    40    70      40    70
    #         /  \            \
    #        60  80           80
    #
    bst.delete(50)
    print(f"In-order traversal: {bst.inorder_traversal()}")
    print("Tree structure:")
    bst.display()

    # ------------------------------------------------------------------
    # EDGE CASES
    # ------------------------------------------------------------------
    print("\n" + "-" * 60)
    print("Edge cases")
    print("-" * 60)

    # Delete non-existent key
    print("\nAttempting to delete 99 (not in tree)...")
    bst.delete(99)
    print(f"In-order traversal (unchanged): {bst.inorder_traversal()}")

    # Delete all remaining nodes
    print("\nDeleting all remaining nodes one by one...")
    for key in [60, 40, 70, 80]:
        bst.delete(key)
        print(f"  Deleted {key}: {bst.inorder_traversal()}")

    print(f"\nTree is empty — Min: {bst.find_min()}, Max: {bst.find_max()}")
    print(f"Height: {bst.height()}, Size: {bst.size()}")


if __name__ == "__main__":
    main()
