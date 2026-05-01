"""Term substitution for first-order logic"""
from copy import deepcopy
from .ast import *

def substitute_term(term: Term, var: str, replacement: Term) -> Term:
    """Replace variable with term in a term"""
    if isinstance(term, Var):
        if term.name == var:
            return deepcopy(replacement)
        return term
    elif isinstance(term, Const):
        return term
    elif isinstance(term, Func):
        return Func(term.name, [substitute_term(a, var, replacement) for a in term.args])
    return term

def substitute(formula: Formula, var: str, replacement: Term) -> Formula:
    """Replace variable with term in a formula"""
    if isinstance(formula, Pred):
        return Pred(formula.name, [substitute_term(a, var, replacement) for a in formula.args])
    elif isinstance(formula, And):
        return And(substitute(formula.left, var, replacement),
                   substitute(formula.right, var, replacement))
    elif isinstance(formula, Or):
        return Or(substitute(formula.left, var, replacement),
                  substitute(formula.right, var, replacement))
    elif isinstance(formula, Implies):
        return Implies(substitute(formula.left, var, replacement),
                       substitute(formula.right, var, replacement))
    elif isinstance(formula, Iff):
        return Iff(substitute(formula.left, var, replacement),
                   substitute(formula.right, var, replacement))
    elif isinstance(formula, Not):
        return Not(substitute(formula.formula, var, replacement))
    elif isinstance(formula, Forall):
        if formula.var == var:
            return formula  # Bound variable - don't substitute
        return Forall(formula.var, substitute(formula.formula, var, replacement))
    elif isinstance(formula, Exists):
        if formula.var == var:
            return formula
        return Exists(formula.var, substitute(formula.formula, var, replacement))
    return formula

def fresh_var(used_vars: set, prefix="x") -> str:
    """Generate a fresh variable name"""
    i = 0
    while True:
        name = f"{prefix}{i}"
        if name not in used_vars:
            return name
        i += 1

def fresh_constant(used_consts: set, prefix="c") -> 'Const':
    """Generate a fresh constant name"""
    i = 0
    while True:
        name = f"{prefix}{i}"
        if name not in used_consts:
            from .ast import Const
            return Const(name)
        i += 1
        