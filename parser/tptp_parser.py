"""Parser for TPTP syntax (to use ILTP directly)"""
"""import re
from prover.ast import *

class TPTPParser:
    def parse_formula(self, tptp_str: str) -> Formula:
    
        # Remove comments
        tptp_str = re.sub(r'%.*$', '', tptp_str, flags=re.MULTILINE)
        
        # Extract the formula inside fof(...)
        match = re.search(r'fof\([^,]+,\s*conjecture,\s*\((.*)\)\s*\)\.', tptp_str, re.DOTALL)
        if match:
            formula_str = match.group(1).strip()
            return self._parse_expression(formula_str)
        return None
    
    def _parse_expression(self, expr: str) -> Formula:
       
        # Remove whitespace
        expr = expr.replace('\n', ' ').strip()
        
        # Handle quantifiers
        if expr.startswith('!['):
            # Universal quantifier: ![X]: ...
            match = re.match(r'!\[([A-Za-z0-9_]+)\]\s*:\s*(.+)', expr)
            if match:
                var = match.group(1)
                body = match.group(2)
                return Forall(var, self._parse_expression(body))
        
        if expr.startswith('?['):
            # Existential quantifier: ?[X]: ...
            match = re.match(r'\?\[([A-Za-z0-9_]+)\]\s*:\s*(.+)', expr)
            if match:
                var = match.group(1)
                body = match.group(2)
                return Exists(var, self._parse_expression(body))
        
        # Handle biconditional (lowest precedence)
        if ' <=> ' in expr:
            parts = expr.split(' <=> ')
            if len(parts) == 2:
                return Iff(self._parse_expression(parts[0]), 
                          self._parse_expression(parts[1]))
        
        # Handle implication
        if ' => ' in expr:
            parts = expr.split(' => ')
            if len(parts) == 2:
                return Implies(self._parse_expression(parts[0]), 
                              self._parse_expression(parts[1]))
        
        # Handle disjunction
        if ' | ' in expr:
            if expr.count(' | ') == 1:
                parts = expr.split(' | ')
                return Or(self._parse_expression(parts[0]), 
                         self._parse_expression(parts[1]))
        
        # Handle conjunction
        if ' & ' in expr:
            if expr.count(' & ') == 1:
                parts = expr.split(' & ')
                return And(self._parse_expression(parts[0]), 
                          self._parse_expression(parts[1]))
        
        # Handle negation
        if expr.startswith('~ '):
            return Not(self._parse_expression(expr[2:]))
        
        # Handle parentheses
        if expr.startswith('(') and expr.endswith(')'):
            return self._parse_expression(expr[1:-1])
        
        # Predicate: P(a,b) or just P (propositional)
        match = re.match(r'([A-Za-z0-9_]+)(?:\((.*)\))?', expr)
        if match:
            pred_name = match.group(1)
            args_str = match.group(2)
            if args_str:
                args = [self._parse_term(a.strip()) for a in args_str.split(',')]
                return Pred(pred_name, args)
            else:
                return Atom(pred_name)
        
        raise Exception(f"Cannot parse: {expr}")
    
    def _parse_term(self, term_str: str):
        Parse a term (constant, variable, or function)
        term_str = term_str.strip()
        
        # Variable (uppercase in TPTP usually)
        if term_str[0].isupper():
            return Var(term_str)
        
        # Function: f(a,b)
        match = re.match(r'([a-z][A-Za-z0-9_]*)\((.*)\)', term_str)
        if match:
            func_name = match.group(1)
            args_str = match.group(2)
            args = [self._parse_term(a.strip()) for a in args_str.split(',')]
            return Func(func_name, args)
        
        # Constant
        return Const(term_str)

def parse_tptp(tptp_str: str) -> Formula:
    parser = TPTPParser()
    return parser.parse_formula(tptp_str)"""




"""TPTP parser for ILTP propositional problems"""
import re
import sys
import os

# Add parent directory to path for direct execution
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from prover.ast import *

class TPTPParser:
    def parse_formula(self, tptp_str: str):
        """Parse a TPTP formula from file content"""
        # Remove comments (lines starting with %)
        lines = []
        for line in tptp_str.split('\n'):
            if not line.strip().startswith('%'):
                lines.append(line)
        tptp_str = '\n'.join(lines)
        
        # Find the conjecture
        # Pattern matches fof(..., conjecture, ( ... )).
        pattern = r'fof\([^,]+,\s*conjecture,\s*\((.*?)\)\s*\)\.'
        match = re.search(pattern, tptp_str, re.DOTALL)
        
        if not match:
            # Try alternative pattern without outer parentheses
            pattern = r'fof\([^,]+,\s*conjecture,\s*(.+?)\s*\)\.'
            match = re.search(pattern, tptp_str, re.DOTALL)
        
        if match:
            formula_str = match.group(1).strip()
            # Remove all newlines and extra spaces, but keep spaces between tokens
            formula_str = ' '.join(formula_str.split())
            return self._parse_expression(formula_str)
        
        return None
    
    def _parse_expression(self, expr: str):
        """Parse a TPTP expression"""
        expr = expr.strip()
        
        # Handle biconditional (<=>)
        if '<=>' in expr:
            # Split on <=> not inside parentheses
            parts = self._split_outer(expr, '<=>')
            if len(parts) == 2:
                return Iff(self._parse_expression(parts[0]), 
                          self._parse_expression(parts[1]))
        
        # Handle implication (=>)
        if '=>' in expr:
            parts = self._split_outer(expr, '=>')
            if len(parts) == 2:
                return Implies(self._parse_expression(parts[0]), 
                              self._parse_expression(parts[1]))
        
        # Handle disjunction (|)
        if '|' in expr:
            parts = self._split_outer(expr, '|')
            if len(parts) == 2:
                return Or(self._parse_expression(parts[0]), 
                         self._parse_expression(parts[1]))
        
        # Handle conjunction (&)
        if '&' in expr:
            parts = self._split_outer(expr, '&')
            if len(parts) == 2:
                return And(self._parse_expression(parts[0]), 
                          self._parse_expression(parts[1]))
        
        # Handle negation (~)
        if expr.startswith('~'):
            rest = expr[1:].strip()
            # Handle case like "~ p" with space
            if rest.startswith('('):
                return Not(self._parse_expression(rest))
            else:
                # Find the end of the negated expression
                return Not(self._parse_expression(rest))
        
        # Handle parentheses
        if expr.startswith('(') and expr.endswith(')'):
            return self._parse_expression(expr[1:-1])
        
        # Handle atoms (propositional variables like p, q, r)
        if expr.isalpha() and len(expr) == 1:
            return Atom(expr)
        
        # Handle predicates (not likely in propositional, but for completeness)
        match = re.match(r'([a-z][a-z0-9]*)\(([^)]+)\)', expr)
        if match:
            pred_name = match.group(1)
            args = [self._parse_term(arg.strip()) for arg in match.group(2).split(',')]
            return Pred(pred_name, args)
        
        # If all else fails, treat as atom
        return Atom(expr)
    
    def _split_outer(self, expr: str, connective: str):
        """Split expression on connective at the outermost level"""
        depth = 0
        conn_len = len(connective)
        for i in range(len(expr) - conn_len + 1):
            if expr[i:i+conn_len] == connective:
                if depth == 0:
                    left = expr[:i].strip()
                    right = expr[i+conn_len:].strip()
                    return [left, right]
            elif expr[i] == '(':
                depth += 1
            elif expr[i] == ')':
                depth -= 1
        return [expr]
    
    def _parse_term(self, term_str: str):
        """Parse a term (for predicate logic)"""
        term_str = term_str.strip()
        if term_str and term_str[0].isupper():
            return Var(term_str)
        if '(' in term_str:
            match = re.match(r'([a-z]+)\(([^)]+)\)', term_str)
            if match:
                func_name = match.group(1)
                args = [self._parse_term(a.strip()) for a in match.group(2).split(',')]
                return Func(func_name, args)
        return Const(term_str)

def parse_tptp(tptp_str: str):
    """Convenience function to parse TPTP formula"""
    parser = TPTPParser()
    return parser.parse_formula(tptp_str)


# Quick test if run directly
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r') as f:
            content = f.read()
            formula = parse_tptp(content)
            print(f"Parsed: {formula}")
            print(f"Type: {type(formula)}")