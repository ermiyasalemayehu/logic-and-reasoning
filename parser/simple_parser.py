"""Simple parser for propositional logic (for initial testing)"""
from prover.ast import Atom, And, Or, Implies, Iff, Not

class SimpleParser:
    def __init__(self):
        self.tokens = []
        self.pos = 0
    
    def parse(self, formula_str: str):
        """Parse a propositional formula"""
        # Remove whitespace
        formula_str = formula_str.replace(" ", "")
        self.tokens = list(formula_str)
        self.pos = 0
        return self._parse_iff()
    
    def _peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None
    
    def _consume(self, expected=None):
        token = self._peek()
        if expected and token != expected:
            raise Exception(f"Expected {expected}, got {token}")
        self.pos += 1
        return token
    
    def _parse_iff(self):
        """Parse <-> (lowest precedence)"""
        left = self._parse_impl()
        if self._peek() == '<':
            self._consume('<')
            self._consume('-')
            self._consume('>')
            right = self._parse_iff()
            return Iff(left, right)
        return left
    
    def _parse_impl(self):
        """Parse ->"""
        left = self._parse_or()
        if self._peek() == '-':
            self._consume('-')
            self._consume('>')
            right = self._parse_impl()
            return Implies(left, right)
        return left
    
    def _parse_or(self):
        """Parse |"""
        left = self._parse_and()
        if self._peek() == '|':
            self._consume('|')
            right = self._parse_or()
            return Or(left, right)
        return left
    
    def _parse_and(self):
        """Parse &"""
        left = self._parse_not()
        if self._peek() == '&':
            self._consume('&')
            right = self._parse_and()
            return And(left, right)
        return left
    
    def _parse_not(self):
        """Parse ~"""
        if self._peek() == '~':
            self._consume('~')
            return Not(self._parse_atom())
        return self._parse_atom()
    
    def _parse_atom(self):
        """Parse propositional atom (p, q, r, etc.)"""
        token = self._consume()
        if token.isalpha():
            return Atom(token)
        elif token == '(':
            expr = self._parse_iff()
            self._consume(')')
            return expr
        raise Exception(f"Unexpected token: {token}")

# Convenience function
def parse_simple(formula_str: str):
    parser = SimpleParser()
    return parser.parse(formula_str)