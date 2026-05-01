"""Sequent data structures for LK'"""
from typing import List, Optional, Set
from .ast import *

class Sequent:
    """A sequent: Γ ⊢ Δ (left formulas, right formulas)"""
    def __init__(self, left: List[Formula], right: List[Formula]):
        self.left = left
        self.right = right
    
    def __eq__(self, other):
        if not isinstance(other, Sequent):
            return False
        # Compare as sets for commutative connectives
        return (set(str(f) for f in self.left) == set(str(f) for f in other.left) and
                set(str(f) for f in self.right) == set(str(f) for f in other.right))
    
    def __hash__(self):
        return hash((frozenset(str(f) for f in self.left),
                     frozenset(str(f) for f in self.right)))
    
    def __repr__(self):
        left_str = ", ".join(str(f) for f in self.left) if self.left else "⊤"
        right_str = ", ".join(str(f) for f in self.right) if self.right else "⊥"
        return f"{left_str} ⊢ {right_str}"

class ProofNode:
    """Node in proof tree"""
    def __init__(self, sequent: Sequent, rule: str = None):
        self.sequent = sequent
        self.rule = rule
        self.children: List[ProofNode] = []
        self.closed = False
        self.parent: Optional[ProofNode] = None
    
    def add_child(self, child: 'ProofNode'):
        self.children.append(child)
        child.parent = self
    
    def is_leaf(self) -> bool:
        return len(self.children) == 0
    
    def __repr__(self):
        return f"Node({self.sequent}, rule={self.rule}, closed={self.closed})"