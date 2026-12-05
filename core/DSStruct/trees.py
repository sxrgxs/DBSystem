from abc import ABC, abstractmethod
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