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