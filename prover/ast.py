"""Abstract Syntax Tree for First-Order Logic"""
from dataclasses import dataclass
from typing import List, Union, Set
from enum import Enum

# ============= Terms =============
@dataclass
class Term:
    pass

@dataclass
class Var(Term):
    name: str
    
    def __str__(self):
        return self.name

@dataclass  
class Const(Term):
    name: str
    
    def __str__(self):
        return self.name

@dataclass
class Func(Term):
    name: str
    args: List[Term]
    
    def __str__(self):
        if not self.args:
            return self.name
        return f"{self.name}({', '.join(str(a) for a in self.args)})"

# ============= Formulas =============
@dataclass
class Formula:
    def free_vars(self) -> Set[str]:
        return set()

@dataclass
class Pred(Formula):
    name: str
    args: List[Term]
    
    def __str__(self):
        if not self.args:
            return self.name
        return f"{self.name}({', '.join(str(a) for a in self.args)})"
    
    def free_vars(self) -> Set[str]:
        return {v.name for t in self.args for v in t.free_vars()}

@dataclass
class And(Formula):
    left: Formula
    right: Formula
    
    def __str__(self):
        return f"({self.left} & {self.right})"
    
    def free_vars(self) -> Set[str]:
        return self.left.free_vars() | self.right.free_vars()

@dataclass
class Or(Formula):
    left: Formula
    right: Formula
    
    def __str__(self):
        return f"({self.left} | {self.right})"
    
    def free_vars(self) -> Set[str]:
        return self.left.free_vars() | self.right.free_vars()

@dataclass
class Implies(Formula):
    left: Formula
    right: Formula
    
    def __str__(self):
        return f"({self.left} -> {self.right})"
    
    def free_vars(self) -> Set[str]:
        return self.left.free_vars() | self.right.free_vars()

@dataclass
class Iff(Formula):
    left: Formula
    right: Formula
    
    def __str__(self):
        return f"({self.left} <-> {self.right})"
    
    def free_vars(self) -> Set[str]:
        return self.left.free_vars() | self.right.free_vars()

@dataclass
class Not(Formula):
    formula: Formula
    
    def __str__(self):
        return f"~{self.formula}"
    
    def free_vars(self) -> Set[str]:
        return self.formula.free_vars()

@dataclass
class Forall(Formula):
    var: str
    formula: Formula
    
    def __str__(self):
        return f"∀{self.var} {self.formula}"
    
    def free_vars(self) -> Set[str]:
        return self.formula.free_vars() - {self.var}

@dataclass
class Exists(Formula):
    var: str
    formula: Formula
    
    def __str__(self):
        return f"∃{self.var} {self.formula}"
    
    def free_vars(self) -> Set[str]:
        return self.formula.free_vars() - {self.var}

# Helper function for propositional atoms (0-ary predicates)
def Atom(name: str) -> Pred:
    """Create a propositional atom (0-ary predicate)"""
    return Pred(name, [])