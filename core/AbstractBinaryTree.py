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