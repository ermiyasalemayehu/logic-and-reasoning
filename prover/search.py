"""Algorithm 2: Naïve backward proof search for LK'"""
from copy import deepcopy
from typing import List, Optional, Set, Tuple
from .ast import *
from .sequent import Sequent, ProofNode
from .subst import substitute, fresh_constant, fresh_var

class Prover:
    def __init__(self, debug=False):
        self.debug = debug
        self.used_terms = {}  # Track used terms per quantified formula
        self.branch_count = 0
    
    def prove(self, formula: Formula, timeout: int = 1000) -> Optional[ProofNode]:
        """Attempt to prove ⊢ formula"""
        # Build initial sequent: ⊢ A
        initial_sequent = Sequent([], [formula])
        root = ProofNode(initial_sequent, "initial")
        
        # Start proof search
        success = self._search(root, timeout)
        
        if success and self.debug:
            print(f"Proof found! Branches: {self.branch_count}")
        elif self.debug:
            print(f"No proof found. Branches explored: {self.branch_count}")
        
        return root if success else None
    
    def _search(self, node: ProofNode, timeout: int, depth: int = 0) -> bool:
        """Recursive backward proof search"""
        if depth > timeout:
            return False
        
        sequent = node.sequent
        
        # Check if branch is already closed
        if self._is_closed(sequent):
            node.closed = True
            return True
        
        # Find applicable rule (Algorithm 2 order)
        rule = self._find_applicable_rule(sequent)
        
        if not rule:
            if self.debug:
                print(f"Dead end: {sequent}")
            return False
        
        rule_name, subgoal_sequents = rule
        
        # Apply rule backwards
        node.rule = rule_name
        
        if len(subgoal_sequents) == 0:
            # Axiom or closing rule
            node.closed = True
            return True
        elif len(subgoal_sequents) == 1:
            # Linear rule
            child = ProofNode(subgoal_sequents[0])
            node.add_child(child)
            return self._search(child, timeout, depth + 1)
        else:
            # Branching rule
            self.branch_count += 1
            for subgoal in subgoal_sequents:
                child = ProofNode(subgoal)
                node.add_child(child)
                if not self._search(child, timeout, depth + 1):
                    return False  # Branch failed
            return True
    
    def _is_closed(self, sequent: Sequent) -> bool:
        """Check if sequent is an axiom (id rule): formula appears on both sides"""
        left_strs = {str(f) for f in sequent.left}
        right_strs = {str(f) for f in sequent.right}
        return bool(left_strs & right_strs)
    
    def _find_applicable_rule(self, sequent: Sequent) -> Optional[Tuple[str, List[Sequent]]]:
        """Find first applicable rule from Algorithm 2 priority order"""
        
        # 1. Check id (handled in is_closed)
        
        # 2. Check ⊤R (right side has ⊤)
        if any(self._is_top(f) for f in sequent.right):
            return ("⊤R", [])
        
        # 3. Check ⊥L (left side has ⊥)
        if any(self._is_bot(f) for f in sequent.left):
            return ("⊥L", [])
        
        # 4. ∧L
        for i, f in enumerate(sequent.left):
            if isinstance(f, And):
                new_left = sequent.left[:i] + [f.left, f.right] + sequent.left[i+1:]
                return ("∧L", [Sequent(new_left, sequent.right[:])])
        
        # 5. ∨R
        for i, f in enumerate(sequent.right):
            if isinstance(f, Or):
                new_right = sequent.right[:i] + [f.left, f.right] + sequent.right[i+1:]
                return ("∨R", [Sequent(sequent.left[:], new_right)])
        
        # 6. →R
        for i, f in enumerate(sequent.right):
            if isinstance(f, Implies):
                new_left = sequent.left[:] + [f.left]
                new_right = sequent.right[:i] + [f.right] + sequent.right[i+1:]
                return ("→R", [Sequent(new_left, new_right)])
        
        # 7. ¬L
        for i, f in enumerate(sequent.left):
            if isinstance(f, Not):
                new_left = sequent.left[:i] + sequent.left[i+1:]
                new_right = sequent.right[:] + [f.formula]
                return ("¬L", [Sequent(new_left, new_right)])
        
        # 8. ¬R
        for i, f in enumerate(sequent.right):
            if isinstance(f, Not):
                new_left = sequent.left[:] + [f.formula]
                new_right = sequent.right[:i] + sequent.right[i+1:]
                return ("¬R", [Sequent(new_left, new_right)])
        
        # 9. Handle Iff (biconditional) on right
        for i, f in enumerate(sequent.right):
            if isinstance(f, Iff):
                left_impl = Implies(f.left, f.right)
                right_impl = Implies(f.right, f.left)
                and_formula = And(left_impl, right_impl)
                new_right = sequent.right[:i] + [and_formula] + sequent.right[i+1:]
                return ("IffR", [Sequent(sequent.left[:], new_right)])
        
        # 10. Handle Iff on left
        for i, f in enumerate(sequent.left):
            if isinstance(f, Iff):
                left_impl = Implies(f.left, f.right)
                right_impl = Implies(f.right, f.left)
                and_formula = And(left_impl, right_impl)
                new_left = sequent.left[:i] + [and_formula] + sequent.left[i+1:]
                return ("IffL", [Sequent(new_left, sequent.right[:])])
        
        # 11. ∀R (right side)
        for i, f in enumerate(sequent.right):
            if isinstance(f, Forall):
                used_vars = self._get_used_vars(sequent)
                fresh = fresh_var(used_vars, "y")
                substituted = substitute(f.formula, f.var, Var(fresh))
                new_right = sequent.right[:i] + [substituted] + sequent.right[i+1:]
                return ("∀R", [Sequent(sequent.left[:], new_right)])
        
        # 12. ∃L (left side)
        for i, f in enumerate(sequent.left):
            if isinstance(f, Exists):
                used_vars = self._get_used_vars(sequent)
                fresh = fresh_var(used_vars, "y")
                substituted = substitute(f.formula, f.var, Var(fresh))
                new_left = sequent.left[:i] + [substituted] + sequent.left[i+1:]
                return ("∃L", [Sequent(new_left, sequent.right[:])])
        
        # 13. ∧R (branching)
        for i, f in enumerate(sequent.right):
            if isinstance(f, And):
                left_goal = Sequent(sequent.left[:], sequent.right[:i] + [f.left] + sequent.right[i+1:])
                right_goal = Sequent(sequent.left[:], sequent.right[:i] + [f.right] + sequent.right[i+1:])
                return ("∧R", [left_goal, right_goal])
        
        # 14. ∨L (branching)
        for i, f in enumerate(sequent.left):
            if isinstance(f, Or):
                left_goal = Sequent(sequent.left[:i] + [f.left] + sequent.left[i+1:], sequent.right[:])
                right_goal = Sequent(sequent.left[:i] + [f.right] + sequent.left[i+1:], sequent.right[:])
                return ("∨L", [left_goal, right_goal])
        
        # 15. →L (branching)
        for i, f in enumerate(sequent.left):
            if isinstance(f, Implies):
                left_goal = Sequent(sequent.left[:i] + [f.right] + sequent.left[i+1:], sequent.right[:])
                right_goal = Sequent(sequent.left[:i] + sequent.left[i+1:], sequent.right[:] + [f.left])
                return ("→L", [left_goal, right_goal])
        
        # 16. ∀L with unused term
        for i, f in enumerate(sequent.left):
            if isinstance(f, Forall):
                key = str(f)
                if key not in self.used_terms:
                    self.used_terms[key] = set()
                available_terms = self._get_available_terms(sequent)
                unused = [t for t in available_terms if str(t) not in self.used_terms[key]]
                if unused:
                    term = unused[0]
                    self.used_terms[key].add(str(term))
                    substituted = substitute(f.formula, f.var, term)
                    new_left = sequent.left[:i] + [substituted] + sequent.left[i+1:]
                    return ("∀L", [Sequent(new_left, sequent.right[:])])
        
        # 17. ∃R with unused term
        for i, f in enumerate(sequent.right):
            if isinstance(f, Exists):
                key = str(f)
                if key not in self.used_terms:
                    self.used_terms[key] = set()
                available_terms = self._get_available_terms(sequent)
                unused = [t for t in available_terms if str(t) not in self.used_terms[key]]
                if unused:
                    term = unused[0]
                    self.used_terms[key].add(str(term))
                    substituted = substitute(f.formula, f.var, term)
                    new_right = sequent.right[:i] + [substituted] + sequent.right[i+1:]
                    return ("∃R", [Sequent(sequent.left[:], new_right)])
        
        # 18. ∀L/∃R with fresh term (last resort)
        for i, f in enumerate(sequent.left):
            if isinstance(f, Forall):
                used_consts = self._get_used_consts(sequent)
                fresh = fresh_constant(used_consts, "c")
                substituted = substitute(f.formula, f.var, fresh)
                new_left = sequent.left[:i] + [substituted] + sequent.left[i+1:]
                return ("∀L (fresh)", [Sequent(new_left, sequent.right[:])])
        
        for i, f in enumerate(sequent.right):
            if isinstance(f, Exists):
                used_consts = self._get_used_consts(sequent)
                fresh = fresh_constant(used_consts, "c")
                substituted = substitute(f.formula, f.var, fresh)
                new_right = sequent.right[:i] + [substituted] + sequent.right[i+1:]
                return ("∃R (fresh)", [Sequent(sequent.left[:], new_right)])
        
        return None
    
    def _is_top(self, f: Formula) -> bool:
        """Check if formula is ⊤ (truth)"""
        return str(f) == "⊤" or (isinstance(f, Pred) and f.name == "⊤")
    
    def _is_bot(self, f: Formula) -> bool:
        """Check if formula is ⊥ (false)"""
        return str(f) == "⊥" or (isinstance(f, Pred) and f.name == "⊥")
    
    def _get_used_vars(self, sequent: Sequent) -> Set[str]:
        """Get all variable names used in sequent"""
        vars = set()
        for f in sequent.left + sequent.right:
            vars.update(f.free_vars())
        return vars
    
    def _get_used_consts(self, sequent: Sequent) -> Set[str]:
        """Get all constant names used in sequent"""
        consts = set()
        
        def extract(term):
            if isinstance(term, Const):
                consts.add(term.name)
            elif isinstance(term, Func):
                for a in term.args:
                    extract(a)
        
        def extract_from_formula(f):
            if isinstance(f, Pred):
                for a in f.args:
                    extract(a)
            elif isinstance(f, (And, Or, Implies, Iff)):
                extract_from_formula(f.left)
                extract_from_formula(f.right)
            elif isinstance(f, Not):
                extract_from_formula(f.formula)
            elif isinstance(f, (Forall, Exists)):
                extract_from_formula(f.formula)
        
        for f in sequent.left + sequent.right:
            extract_from_formula(f)
        
        return consts
    
    def _get_available_terms(self, sequent: Sequent) -> List[Term]:
        """Get all terms available for instantiation"""
        terms = []
        
        def collect(term):
            if isinstance(term, Const):
                terms.append(term)
            elif isinstance(term, Func):
                terms.append(term)
                for a in term.args:
                    collect(a)
        
        def collect_from_formula(f):
            if isinstance(f, Pred):
                for a in f.args:
                    collect(a)
        
        for f in sequent.left + sequent.right:
            collect_from_formula(f)
        
        # Add default constant if no terms
        if not terms:
            terms.append(Const("a"))
        
        return list(set(terms))  # Remove duplicates