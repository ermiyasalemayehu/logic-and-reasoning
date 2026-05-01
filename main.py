import sys
import time
from pathlib import Path

from prover.ast import *
from prover.search import Prover
from parser.simple_parser import parse_simple
from parser.tptp_parser import parse_tptp

def test_basic():
    """Test on simple prop
    ositional formulas"""
    print("=" * 50)
    print("Testing Basic Propositional Formulas")
    print("=" * 50)
    
    test_cases = [
        ("p -> p", True, "Tautology"),
        ("(p -> q) -> (~q -> ~p)", True, "Contrapositive"),
        ("(~p -> q) <-> (~q -> p)", True, "LCL181"),
        ("p & ~p", False, "Contradiction (should fail)"),
    ]
    
    prover = Prover(debug=True)
    
    for formula_str, expected, name in test_cases:
        print(f"\n--- {name}: {formula_str} ---")
        formula = parse_simple(formula_str)
        start = time.time()
        result = prover.prove(formula, timeout=100)
        elapsed = time.time() - start
        
        success = result is not None
        status = "✓ PROVED" if success else "✗ FAILED"
        expected_status = "✓" if expected else "✗"
        print(f"Result: {status} (expected {expected_status}) in {elapsed:.3f}s")
        
        if success != expected:
            print(f"  WARNING: Unexpected result!")

def test_tptp_file(filepath: str):
    """Test a single TPTP file from ILTP"""
    print(f"\n--- Testing: {filepath} ---")
    with open(filepath, 'r') as f:
        content = f.read()
    
    formula = parse_tptp(content)
    if formula is None:
        print("Failed to parse formula")
        return
    
    print(f"Formula: {formula}")
    
    prover = Prover(debug=True)
    start = time.time()
    result = prover.prove(formula, timeout=200)
    elapsed = time.time() - start
    
    if result:
        print(f"✓ PROVED in {elapsed:.3f}s")
    else:
        print(f"✗ FAILED in {elapsed:.3f}s")

def main():
    if len(sys.argv) > 1:
        # Test a TPTP file
        test_tptp_file(sys.argv[1])
    else:
        # Run basic tests
        test_basic()
        
        # Optional: test ILTP file if available
        import os
        test_file = Path("../data/ILTP-v1.1.2-firstorder/Problems/LCL/LCL181+1.p")
        if test_file.exists():
            print("\n" + "=" * 50)
            print("Testing ILTP File: LCL181+1.p")
            print("=" * 50)
            test_tptp_file(str(test_file))

if __name__ == "__main__":
    main()