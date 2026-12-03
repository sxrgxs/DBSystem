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