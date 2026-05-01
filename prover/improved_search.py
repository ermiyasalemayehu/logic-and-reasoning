"""Improved version with heuristics and optimizations"""

"""from .search import Prover

class ImprovedProver(Prover):
    def __init__(self, debug=False):
        super().__init__(debug)
        self.lemma_cache = set()  # Cache proved sequents
        self.visited = set()      # Loop detection
    
    def _search(self, node: ProofNode, timeout: int, depth: int = 0) -> bool:
       
        # Check cache
        if node.sequent in self.lemma_cache:
            node.closed = True
            return True
        
        # Loop detection
        seq_hash = hash(node.sequent)
        if seq_hash in self.visited:
            return False  # Already tried this sequent
        self.visited.add(seq_hash)
        
        # Heuristic: prioritize smaller formulas first
        sequent = node.sequent
        # (Implement your improvements here)
        
        return super()._search(node, timeout, depth)
    
    def _apply_heuristic_term_selection(self, terms):

    
        # Sort terms by frequency in current sequent
        return sorted(terms, key=lambda t: self._term_occurrence(t), reverse=True)"""





"""Improved prover with caching and heuristics"""
from .search import Prover

class ImprovedProver(Prover):
    def __init__(self, debug=False):
        super().__init__(debug)
        self.proved_cache = set()
        self.failed_cache = set()
        self.visited = set()
        self.depth_limit = 100  # Add depth limit to prevent infinite recursion
    
    def _search(self, node, timeout, depth=0):
        # Depth limit check
        if depth > self.depth_limit:
            return False
        
        # Create a key for caching (use string representation for simplicity)
        seq_key = self._sequent_key(node.sequent)
        
        # Check cache - but only if we're not in a branch context
        # Cache should only be used for complete sequents, not during search
        if depth == 0:  # Only cache at top level
            if seq_key in self.proved_cache:
                node.closed = True
                return True
            if seq_key in self.failed_cache:
                return False
        
        # Loop detection with depth
        visit_key = (seq_key, depth % 10)  # Add depth to avoid false positives
        if visit_key in self.visited:
            return False
        self.visited.add(visit_key)
        
        # Call parent search
        result = super()._search(node, timeout, depth)
        
        # Update cache only at top level or on complete proofs
        if depth == 0:
            if result:
                self.proved_cache.add(seq_key)
            else:
                self.failed_cache.add(seq_key)
        
        self.visited.remove(visit_key)
        return result
    
    def _sequent_key(self, sequent):
        """Create a normalized key for sequent caching"""
        # Sort formulas for consistent comparison
        left_sorted = sorted(str(f) for f in sequent.left)
        right_sorted = sorted(str(f) for f in sequent.right)
        return (tuple(left_sorted), tuple(right_sorted))
    
    def prove(self, formula, timeout=1000):
        """Override prove to reset caches for each proof"""
        self.proved_cache = set()
        self.failed_cache = set()
        self.visited = set()
        return super().prove(formula, timeout)