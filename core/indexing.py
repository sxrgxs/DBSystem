from abc import ABC, abstractmethod
from typing import Any
from collections.abc import Iterable

class Position(ABC):
    @property
    @abstractmethod
    def element(self):
        """Return the element stored at this position.
        Raise an exception if the position is no longer valid.
        """
        pass

class Tree(ABC):
    """Abstract base class representing a tree structure with an arbitrary number of children."""

    @abstractmethod
    def __len__(self) -> int:
        """Return the total number of elements in the tree."""
        pass

    @property
    @abstractmethod
    def is_empty(self) -> bool:
        """Return True if the tree is empty."""
        pass

    @abstractmethod
    def __iter__(self):
        """Generate an iteration of the tree's elements."""
        pass

    @abstractmethod
    def positions(self) -> Iterable[Position]:
        """Generate an iteration of the tree's positions."""
        pass

    @property
    @abstractmethod
    def root(self) -> Position:
        """Return the root Position of the tree (or None if tree is empty)."""
        pass

    @abstractmethod
    def parent(self, p: Position) -> Position:
        """Return the Position of p's parent (or None if p is root)."""
        pass

    @abstractmethod
    def children(self, p: Position) -> Iterable[Position]:
        """Return an iterable collection containing the children of Position p."""
        pass

    @abstractmethod
    def num_children(self, p: Position) -> int:
        """Return the number of children that Position p has."""
        pass

    @abstractmethod
    def is_internal(self, p: Position) -> bool:
        """Return True if Position p has at least one child."""
        pass

    @abstractmethod
    def is_external(self, p: Position) -> bool:
        """Return True if Position p has no children."""
        pass

    @abstractmethod
    def is_root(self, p: Position) -> bool:
        """Return True if Position p represents the root of the tree."""
        pass

class BinaryTree(Tree):
    """Abstract base class representing a binary tree structure,
    in which each node has at most two children.
    """

    @abstractmethod
    def left(self, p: Position) -> Position:
        """Return the Position of p's left child (or None if no child exists)."""
        pass

    @abstractmethod
    def right(self, p: Position) -> Position:
        """Return the Position of p's right child (or None if no child exists)."""
        pass

    @abstractmethod
    def sibling(self, p: Position) -> Position:
        """Return the Position of p's sibling (or None if no sibling exists)."""
        pass

class AbstractTree(Tree):
    """An abstract base class providing some functionality of the Tree ABC."""

    @property
    def is_empty(self) -> bool:
        """Return True if the tree is empty."""
        return len(self) == 0

    def is_internal(self, p) -> bool:
        """Return True if Position p has at least one child."""
        return self.num_children(p) > 0

    def is_external(self, p) -> bool:
        """Return True if Position p has no children."""
        return self.num_children(p) == 0

    def is_root(self, p) -> bool:
        """Return True if Position p is the root of the tree."""
        return p == self.root

    def depth(self, p) -> int:
        """Return the number of levels separating Position p from the root."""
        if self.is_root(p):
            return 0
        else:
            return 1 + self.depth(self.parent(p))

    def height_bad(self) -> int:
        """Return the height of the tree.
        Works, but quadratic worst-case time.
        """
        h = 0
        for p in self.positions():
            if self.is_external(p):              # only consider leaf positions
                h = max(h, self.depth(p))
        return h

    def height(self, p) -> int:
        """Return the height of the subtree rooted at Position p."""
        h = 0                                    # base case if p is external
        for c in self.children(p):
            h = max(h, 1 + self.height(c))
        return h

    # ---------------- traversals (Section 14) ----------------
    def __iter__(self):
        """Generate an iteration of the elements stored in the tree."""
        for p in self.positions():
            yield p.element

    def positions(self) -> Iterable[Position]:
        """Generate an iteration of the tree's positions using preorder traversal by default."""
        return self.preorder()

    def _subtree_preorder(self, p: Position) -> Iterable[Position]:
        """Generate a preorder iteration of positions in subtree rooted at p."""
        yield p  # for preorder, visit the position before exploring subtrees
        for c in self.children(p):
            yield from self._subtree_preorder(c)

    def preorder(self) -> Iterable[Position]:
        """Generate a preorder iteration of positions in the tree."""
        if not self.is_empty:
            yield from self._subtree_preorder(self.root)

    def _subtree_postorder(self, p: Position) -> Iterable[Position]:
        """Generate a postorder iteration of positions in subtree rooted at p."""
        for c in self.children(p):
            yield from self._subtree_postorder(c)
        yield p  # for postorder, visit position after exploring subtrees

    def postorder(self) -> Iterable[Position]:
        """Generate a postorder iteration of positions in the tree."""
        if not self.is_empty:
            yield from self._subtree_postorder(self.root)



class AbstractBinaryTree(BinaryTree, AbstractTree):
    """An abstract base class providing some functionality of the BinaryTree ABC."""

    def sibling(self, p: Position) -> Position:
        """Return the Position of p's sibling (or None if no sibling exists)."""
        parent = self.parent(p)
        if parent is None:
            return None
        if p == self.left(parent):
            return self.right(parent)
        else:
            return self.left(parent)

    def num_children(self, p: Position) -> int:
        """Return the number of children of Position p."""
        count = 0
        if self.left(p) is not None:
            count += 1
        if self.right(p) is not None:
            count += 1
        return count

    def children(self, p: Position) -> Iterable[Position]:
        """Generate an iteration of Positions representing p's children."""
        if self.left(p) is not None:
            yield self.left(p)
        if self.right(p) is not None:
            yield self.right(p)

    # ---------------- traversals (Section 14) ----------------
    def positions(self) -> Iterable[Position]:
        """Generate an iteration of the tree's positions using inorder traversal by default."""
        return self.inorder()

    def _subtree_inorder(self, p: Position) -> Iterable[Position]:
        """Generate an inorder iteration of positions in subtree rooted at p."""
        if self.left(p) is not None:
            yield from self._subtree_inorder(self.left(p))
        yield p
        if self.right(p) is not None:
            yield from self._subtree_inorder(self.right(p))

    def inorder(self) -> Iterable[Position]:
        """Generate an inorder iteration of positions in the tree."""
        if not self.is_empty:
            yield from self._subtree_inorder(self.root)

class LinkedBinaryTree(AbstractBinaryTree):
    # ---------------- nested Node class ----------------
    class _Node(Position):

        def __init__(self, e, parent=None, left=None, right=None):
            self._element = e                  # an element stored at this node
            self._parent = parent              # a reference to the parent node (if any)
            self._left = left                  # a reference to the left child (if any)
            self._right = right                # a reference to the right child (if any)

        @property
        def element(self):
            """Return the element stored at this node.
            Raise error if node is no longer valid.
            """
            if self._parent is self:           # convention for defunct node
                raise ValueError("Position no longer valid")
            return self._element
    # ---------------- end of nested Node class ----------------

    # LinkedBinaryTree initializer
    def __init__(self):
        """Constructs an empty binary tree."""
        self._root = None                      # root of the tree
        self._size = 0                         # number of nodes in the tree

    # protected utilities
    def _validate(self, p):
        """Validates the position and returns it as a node."""
        if not isinstance(p, self._Node):
            raise TypeError("p must be a Position")
        if p._parent is p:                     # convention for defunct node
            raise ValueError("p is no longer in the tree")
        return p

    # accessor methods (not already implemented in AbstractBinaryTree)
    def __len__(self):
        """Returns the number of nodes in the tree."""
        return self._size

    @property
    def root(self):
        """Returns the root Position of the tree (or None if tree is empty)."""
        return self._root

    def parent(self, p):
        """Returns the Position of p's parent (or None if p is root)."""
        node = self._validate(p)
        return node._parent

    def left(self, p):
        """Returns the Position of p's left child (or None if no child exists)."""
        node = self._validate(p)
        return node._left

    def right(self, p):
        """Returns the Position of p's right child (or None if no child exists)."""
        node = self._validate(p)
        return node._right

    # update methods supported by this class
    def add_root(self, e):
        """Places element e at the root of an empty tree and returns its new Position."""
        if self._root is not None:
            raise ValueError("Tree is not empty")
        self._root = self._Node(e)
        self._size = 1
        return self._root

    def add_left(self, p, e):
        """Creates a new left child of Position p storing element e; returns its Position."""
        parent = self._validate(p)
        if parent._left is not None:
            raise ValueError("p already has a left child")
        child = self._Node(e, parent)
        parent._left = child
        self._size += 1
        return child

    def add_right(self, p, e):
        """Creates a new right child of Position p storing element e; returns its Position."""
        parent = self._validate(p)
        if parent._right is not None:
            raise ValueError("p already has a right child")
        child = self._Node(e, parent)
        parent._right = child
        self._size += 1
        return child

    def set(self, p, e):
        """Replaces the element at Position p with e and returns the replaced element."""
        node = self._validate(p)
        temp = node._element
        node._element = e
        return temp

    def attach(self, p, t1, t2):
        """Attaches trees t1 and t2 as left and right subtrees of external p."""
        node = self._validate(p)
        if self.is_internal(p):
            raise ValueError("p must be a leaf")
        self._size += len(t1) + len(t2)
        if not t1.is_empty:
            t1._root._parent = node
            node._left = t1._root
            t1._root = None
            t1._size = 0
        if not t2.is_empty:
            t2._root._parent = node
            node._right = t2._root
            t2._root = None
            t2._size = 0

    def remove(self, p):
        """Removes the node at Position p and replaces it with its child, if any."""
        node = self._validate(p)
        if self.num_children(p) == 2:
            raise ValueError("p has two children")
        child = node._left if node._left is not None else node._right
        if child is not None:
            child._parent = node._parent
        if node == self._root:
            self._root = child
        else:
            parent = node._parent
            if node == parent._left:
                parent._left = child
            else:
                parent._right = child
        self._size -= 1
        temp = node._element
        node._element = None
        node._left = None
        node._right = None
        node._parent = node                    # our convention for defunct node
        return temp

class Entry(ABC):
    """Abstract base class representing a key-value pair."""

    @property
    @abstractmethod
    def key(self):
        """Return the key stored in this entry."""
        pass

    @property
    @abstractmethod
    def value(self):
        """Return the value stored in this entry."""
        pass

class Map(ABC):
    """Abstract base class representing the Map ADT."""

    @abstractmethod
    def __len__(self) -> int:
        """Return the number of entries in the map."""
        pass

    @property
    @abstractmethod
    def is_empty(self) -> bool:
        """Return True if the map is empty, and False otherwise."""
        pass

    @abstractmethod
    def get(self, k) -> Any:
        """Return the value associated with key k, if such an entry exists; otherwise return None."""
        pass

    @abstractmethod
    def put(self, k, v) -> Any:
        """Insert or replace entry (k, v) in the map.
        If no entry with key k exists, add (k, v) and return None.
        Otherwise, replace the existing value and return the old value.
        """
        pass

    @abstractmethod
    def remove(self, k) -> Any:
        """Remove the entry with key equal to k and return its value.
        If no such entry exists, return None.
        """
        pass

    @abstractmethod
    def key_set(self) -> Iterable:
        """Return an iterable collection containing all the keys stored in the map."""
        pass

    @abstractmethod
    def values(self) -> Iterable:
        """Return an iterable collection containing all the values stored in the map
        (with repetition if multiple keys map to the same value).
        """
        pass

    @abstractmethod
    def entry_set(self) -> Iterable[Entry]:
        """Return an iterable collection containing all the key-value entries in the map."""
        pass

class SortedMap(Map):
    """Abstract base class representing a sorted map ADT.
    Extends the Map ADT with additional methods that take advantage
    of the ordering of keys.
    """

    @property
    @abstractmethod
    def first_entry(self) -> Entry | None:
        """Return the entry with the smallest key value, or None if the map is empty."""
        pass

    @property
    @abstractmethod
    def last_entry(self) -> Entry | None:
        """Return the entry with the largest key value, or None if the map is empty."""
        pass

    @abstractmethod
    def ceiling_entry(self, k) -> Entry | None:
        """Return the entry with the least key value greater than or equal to k,
        or None if no such entry exists.
        """
        pass

    @abstractmethod
    def floor_entry(self, k) -> Entry | None:
        """Return the entry with the greatest key value less than or equal to k,
        or None if no such entry exists.
        """
        pass

    @abstractmethod
    def higher_entry(self, k) -> Entry | None:
        """Return the entry with the least key value strictly greater than k,
        or None if no such entry exists.
        """
        pass

    @abstractmethod
    def lower_entry(self, k) -> Entry | None:
        """Return the entry with the greatest key value strictly less than k,
        or None if no such entry exists.
        """
        pass

    @abstractmethod
    def sub_map(self, from_key, to_key) -> Iterable[Entry]:
        """Return an iterable collection of all entries with key greater than or equal to from_key,
        but strictly less than to_key.
        """
        pass

class AbstractMap(Map):
    """Abstract base class that partially implements the Map interface."""

    # -------------------- nested _MapEntry class --------------------
    class _MapEntry(Entry):
        """Lightweight composite to store key-value pairs as map entries (protected use)."""

        def __init__(self, key, value) -> None:
            self._key = key
            self._value = value

        @property
        def key(self) -> Any:
            """Return the key stored in this entry."""
            return self._key

        @property
        def value(self) -> Any:
            """Return the value stored in this entry."""
            return self._value

        # -------- protected mutator --------
        def _set_value(self, value) -> Any:
            """Replace the value stored in this entry and return the old one."""
            old = self._value
            self._value = value
            return old
    # ------------------ end of nested _MapEntry class ------------------

    # ------------------------ concrete methods ------------------------
    @property
    def is_empty(self) -> bool:
        """Return True if the map is empty."""
        return len(self) == 0

    def key_set(self) -> Iterable:
        """Return an iterable collection containing all the keys stored in the map."""
        for entry in self.entry_set():
            yield entry.key

    def values(self) -> Iterable:
        """Return an iterable collection containing all the values stored in the map."""
        for entry in self.entry_set():
            yield entry.value

class AbstractSortedMap(AbstractMap, SortedMap):
    """Abstract base class for a sorted map implementation."""

    # -------------------- nested _MapEntry class --------------------
    class _MapEntry(AbstractMap._MapEntry):
        """Inherits key-value storage and defines comparison magic methods based on keys."""

        def __eq__(self, other) -> bool:
            return self._key == other._key

        def __ne__(self, other) -> bool:
            return self._key != other._key

        def __lt__(self, other) -> bool:
            return self._key < other._key

        def __le__(self, other) -> bool:
            return self._key <= other._key

        def __gt__(self, other) -> bool:
            return self._key > other._key

        def __ge__(self, other) -> bool:
            return self._key >= other._key
    # ------------------ end of nested _MapEntry class ------------------

    # ------------------------ utility methods ------------------------
    def _check_key(self, key) -> bool:
        """Validate that the key supports comparison operations (eq and lt at minimum)."""
        try:
            key == key
            key < key
        except Exception:
            raise ValueError(
                "Key type must support comparison operations (__eq__ and __lt__ at minimum)"
            )
        return True

class TreeMap(AbstractSortedMap):
    """A sorted map implementation using a binary search tree."""

    def __init__(self) -> None:
        """Create an empty TreeMap."""
        self._tree = LinkedBinaryTree()
        self._tree.add_root(None)  # create a sentinel leaf as root

    # --------------------------- Nonpublic utilities ---------------------------
    def _subtree_search(self, p, key) -> Position:
        """Return Position of key in subtree rooted at p, or last node reached."""
        if self._tree.is_external(p):
            return p                      # key not found; return the final leaf
        entry = p.element
        if key == entry.key:
            return p                      # key found; return its position
        elif key < entry.key:
            return self._subtree_search(self._tree.left(p), key)     # search left subtree
        else:
            return self._subtree_search(self._tree.right(p), key)    # search right subtree

    def _expand_external(self, p, entry) -> None:
        """Convert an external node into an internal node storing entry, with two external children."""
        self._tree.set(p, entry)          # store new entry at p
        self._tree.add_left(p, None)      # add new sentinel leaves as children
        self._tree.add_right(p, None)

    def _tree_min(self, p) -> Position:
        """Return the Position with minimum key in subtree rooted at p."""
        walk = p
        while not self._tree.is_external(self._tree.left(walk)):
            walk = self._tree.left(walk)
        return walk

    def _tree_max(self, p) -> Position:
        """Return the Position with maximum key in subtree rooted at p."""
        walk = p
        while not self._tree.is_external(self._tree.right(walk)):
            walk = self._tree.right(walk)
        return walk

    # ------------------------------ Map methods ------------------------------
    def __len__(self) -> int:
        """Return the number of entries in the map."""
        # internal nodes only
        return len(self._tree) // 2

    def get(self, k) -> Any:
        """Return the value associated with key k, or None if not found."""
        if self.is_empty:
            return None
        p = self._subtree_search(self._tree.root, k)
        if self._tree.is_external(p):
            return None                   # unsuccessful search
        return p.element.value            # match found

    def put(self, k, v) -> Any:
        """Insert or replace entry (k, v) in the map."""
        self._check_key(k)
        p = self._subtree_search(self._tree.root, k)
        if self._tree.is_external(p):                 # key not found; add new entry
            self._expand_external(p, self._MapEntry(k, v))
            return None
        old_value = p.element._set_value(v)           # key found; replace value
        return old_value

    def remove(self, k) -> Any:
        """Remove the entry with key k and return its value, or None if not found."""
        if self.is_empty:
            return None

        p = self._subtree_search(self._tree.root, k)
        if self._tree.is_external(p):
            return None     # key not found

        old_value = p.element.value
        if self._tree.is_internal(self._tree.left(p)) and self._tree.is_internal(self._tree.right(p)):
            # replace with in-order successor
            replacement = self._tree_min(self._tree.right(p))
            self._tree.set(p, replacement.element)
            p = replacement  # now remove the successor

        # now p has at most one internal child
        child_sentinel = self._tree.left(p) if self._tree.is_internal(self._tree.right(p)) else self._tree.right(p)
        self._tree.remove(child_sentinel)
        self._tree.remove(p)
        return old_value

    def entry_set(self) -> Iterable[Entry]:
        """Generate an iteration of all key-value entries in sorted order."""
        for p in self._tree.inorder():
            if self._tree.is_internal(p):
                yield p.element

    # --------------------------- SortedMap methods ---------------------------
    @property
    def first_entry(self) -> Entry | None:
        """Return entry with smallest key, or None if empty."""
        if self.is_empty:
            return None
        p = self._tree_min(self._tree.root)
        return p.element

    @property
    def last_entry(self) -> Entry | None:
        """Return entry with largest key, or None if empty."""
        if self.is_empty:
            return None
        p = self._tree_max(self._tree.root)
        return p.element

    def ceiling_entry(self, k) -> Entry | None:
        """Return entry with least key >= k, or None if no such key."""
        if self.is_empty:
            return None
        p = self._tree.root
        best = None
        while self._tree.is_internal(p):
            if k == p.element.key:
                return p.element                      # exact match found
            elif k < p.element.key:
                best = p                              # candidate key >= k
                p = self._tree.left(p)                # move left to find smaller candidate
            else:
                p = self._tree.right(p)               # move right to find larger keys
        return best.element if best is not None else None

    def floor_entry(self, k) -> Entry | None:
        """Return entry with greatest key <= k, or None if no such key."""
        if self.is_empty:
            return None
        p = self._tree.root
        best = None
        while self._tree.is_internal(p):
            if k == p.element.key:
                return p.element                      # exact match found
            elif k < p.element.key:
                p = self._tree.left(p)                # move left to find smaller keys
            else:
                best = p                              # candidate key <= k
                p = self._tree.right(p)               # move right to find larger candidate
        return best.element if best is not None else None

    def higher_entry(self, k) -> Entry | None:
        """Return entry with least key > k, or None if no such key."""
        if self.is_empty:
            return None
        p = self._tree.root
        best = None
        while self._tree.is_internal(p):
            if k >= p.element.key:
                # Go right: all keys in left subtree are <= current key
                p = self._tree.right(p)
            else:
                # Candidate (strictly greater than k)
                best = p
                p = self._tree.left(p)
        return best.element if best is not None else None

    def lower_entry(self, k) -> Entry | None:
        """Return entry with greatest key < k, or None if no such key."""
        if self.is_empty:
            return None
        p = self._tree.root
        best = None
        while self._tree.is_internal(p):
            if k <= p.element.key:
                # Go left: all keys in right subtree are >= current key
                p = self._tree.left(p)
            else:
                # Candidate (strictly less than k)
                best = p
                p = self._tree.right(p)
        return best.element if best is not None else None

    def sub_map(self, from_key, to_key) -> Iterable[Entry]:
        """Generate an iteration of entries with from_key <= key < to_key."""
        def recurse(p) -> Iterable[Entry]:
            if self._tree.is_internal(p):
                key = p.element.key
                if key > from_key:
                    yield from recurse(self._tree.left(p))       # explore left subtree
                if from_key <= key < to_key:
                    yield p.element                              # report key in range
                if key < to_key:
                    yield from recurse(self._tree.right(p))      # explore right subtree

        if not self.is_empty:
            yield from recurse(self._tree.root)


## Section 20 - AVL Trees
class BalanceableBinaryTree(LinkedBinaryTree):
    """A specialized version of LinkedBinaryTree with support for balancing."""

    # ---------------- nested _Node class ----------------
    class _Node(LinkedBinaryTree._Node):
        """Node of a balanceable binary tree, storing an auxiliary integer field.
        Inherited methods create nodes with self._Node, so they create this class.
        """

        def __init__(self, e, parent=None, left=None, right=None) -> None:
            super().__init__(e, parent, left, right)
            self._aux = 0  # auxiliary data (e.g., height, balance factor, color)

    # ---------------- positional-based auxiliary methods ----------------
    def get_aux(self, p) -> int:
        """Return the auxiliary value for position p."""
        node = self._validate(p)
        return node._aux

    def set_aux(self, p, value) -> None:
        """Set the auxiliary value for position p."""
        node = self._validate(p)
        node._aux = value

    # ---------------- rotation and restructuring methods ----------------
    def _relink(self, parent, child, make_left_child) -> None:
        """Relink a parent node with its oriented child node."""
        if child is not None:
            child._parent = parent
        if make_left_child:
            parent._left = child
        else:
            parent._right = child

    def rotate(self, p) -> None:
        """Rotate Position p above its parent."""
        x = self._validate(p)
        y = x._parent
        z = y._parent  # grandparent (possibly None)

        if z is None:
            # x becomes the root of the tree
            self._root = x
            x._parent = None
        else:
            # x becomes direct child of z
            self._relink(z, x, y == z._left)

        # Perform rotation (transfer of middle subtree)
        if x == y._left:
            self._relink(y, x._right, True)
            self._relink(x, y, False)
        else:
            self._relink(y, x._left, False)
            self._relink(x, y, True)

    def restructure(self, x) -> Position:
        """Perform a trinode restructuring of Position x with its parent/grandparent."""
        y = self.parent(x)
        z = self.parent(y)

        if (x == self.right(y)) == (y == self.right(z)):
            # Matching alignments: single rotation
            self.rotate(y)
            return y
        else:
            # Opposite alignments: double rotation
            self.rotate(x)
            self.rotate(x)
            return x

class AVLTreeMap(TreeMap):
    """A sorted map implementation using an AVL-balanced binary search tree."""

    def __init__(self) -> None:
        """Create an empty AVLTreeMap using a balanceable binary tree."""
        self._tree = BalanceableBinaryTree()
        self._tree.add_root(None)  # create a sentinel external root

    # --------------------------- Height and balance utilities ---------------------------
    def _height(self, p) -> int:
        """Return the cached height of the given tree position."""
        return self._tree.get_aux(p)

    def _recompute_height(self, p) -> None:
        """Recompute the height of the given position based on its children's heights."""
        self._tree.set_aux(
            p,
            1 + max(
                self._height(self._tree.left(p)),
                self._height(self._tree.right(p))
            ),
        )

    def _is_balanced(self, p) -> bool:
        """Return True if position p has balance factor between -1 and 1 (inclusive)."""
        return abs(
            self._height(self._tree.left(p)) - self._height(self._tree.right(p))
        ) <= 1

    def _taller_child(self, p) -> Position:
        """Return the child of p with height no smaller than that of the other child."""
        left_height = self._height(self._tree.left(p))
        right_height = self._height(self._tree.right(p))

        if left_height > right_height:
            return self._tree.left(p)
        elif left_height < right_height:
            return self._tree.right(p)
        else:
            # Equal height children; break tie while matching parent orientation
            if self._tree.is_root(p):
                return self._tree.left(p)
            parent = self._tree.parent(p)
            if p == self._tree.left(parent):
                return self._tree.left(p)
            else:
                return self._tree.right(p)

    # --------------------------- Rebalancing utilities ---------------------------
    def _rebalance(self, p) -> None:
        """Utility to restore AVL balance up the path from p."""
        while p is not None:
            old_height = self._height(p)
            if not self._is_balanced(p):
                # Imbalance detected -> perform trinode restructuring
                p = self._tree.restructure(self._taller_child(self._taller_child(p)))
                # After restructure, recompute heights of children and self
                self._recompute_height(self._tree.left(p))
                self._recompute_height(self._tree.right(p))
            self._recompute_height(p)
            new_height = self._height(p)
            if old_height == new_height:
                break
            p = self._tree.parent(p)

    def _rebalance_insert(self, p) -> None:
        """Rebalancing hook called after insertion."""
        self._rebalance(p)

    def _rebalance_delete(self, p) -> None:
        """Rebalancing hook called after deletion."""
        if not self._tree.is_root(p):
            self._rebalance(self._tree.parent(p))

    # --------------------------- Overridden Map methods ---------------------------
    def put(self, k, v) -> Any:
        """Insert or replace entry (k, v) in the map, rebalancing as necessary."""
        self._check_key(k)
        p = self._subtree_search(self._tree.root, k)

        if self._tree.is_external(p):
            # Key not found: expand external and rebalance
            self._expand_external(p, self._MapEntry(k, v))
            self._rebalance_insert(p)
            return None
        else:
            # Replace existing key (no rebalance needed)
            old_value = p.element._set_value(v)
            return old_value

    def remove(self, k) -> Any:
        """Remove the entry with key k and return its value, rebalancing as necessary."""
        if self.is_empty:
            return None

        p = self._subtree_search(self._tree.root, k)
        if self._tree.is_external(p):
            # Key not found
            return None

        old_value = p.element.value

        # Case: two internal children -> replace with in-order predecessor
        if self._tree.is_internal(self._tree.left(p)) and self._tree.is_internal(self._tree.right(p)):
            replacement = self._tree_max(self._tree.left(p))
            self._tree.set(p, replacement.element)
            p = replacement

        # Now p has at most one internal child
        child_sentinel = self._tree.left(p) if self._tree.is_external(self._tree.left(p)) else self._tree.right(p)
        sibling = self._tree.sibling(child_sentinel)

        self._tree.remove(child_sentinel)
        self._tree.remove(p)
        self._rebalance_delete(sibling)

        return old_value

    def bulk_load(self, items):
        """Build a balanced AVL tree from (key, value) pairs."""

        items = sorted(items, key=lambda item: item[0])

        # Create a new tree with an external root
        self._tree = BalanceableBinaryTree()
        root = self._tree.add_root(None)

        def build(p, start, end):
            if start >= end:
                return

            mid = (start + end) // 2
            key, value = items[mid]

            # Convert the external node into an internal node
            self._tree.set(p, self._MapEntry(key, value))

            left = self._tree.add_left(p, None)
            right = self._tree.add_right(p, None)

            # Build left and right subtrees
            build(left, start, mid)
            build(right, mid + 1, end)

            # Calculate the height of the current node
            self._recompute_height(p)

        build(root, 0, len(items))