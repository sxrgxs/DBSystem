from .trees import LinkedBinaryTree
from .trees import Position
from abc import ABC, abstractmethod
from typing import Any
from collections.abc import Iterable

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

class TreeMap(LinkedBinaryTree, AbstractSortedMap):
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
