#!/usr/bin/env python3
"""Test prover on simple propositional formulas"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from prover.search import Prover
from parser.simple_parser import parse_simple

def run_tests(debug=False):
    """Run all simple tests"""
    print("\n" + "="*60)
    print("TESTING PROPOSITIONAL FORMULAS")
    print("="*60)
    
    test_cases = [
        # Easy tautologies
        ("p -> p", True, "Identity"),
        ("p -> (q -> p)", True, "Weakening"),
        ("(p -> (q -> r)) -> ((p -> q) -> (p -> r))", True, "Distribution"),
        
        # Contrapositive
        ("(p -> q) -> (~q -> ~p)", True, "Contrapositive"),
        
        # De Morgan's laws
        ("~(p & q) <-> (~p | ~q)", True, "De Morgan 1"),
        ("~(p | q) <-> (~p & ~q)", True, "De Morgan 2"),
        
        # LCL181 from ILTP
        ("(~p -> q) <-> (~q -> p)", True, "LCL181"),
        
        # Peirce's law
        ("((p -> q) -> p) -> p", True, "Peirce's law"),
        
        # Should fail (not tautologies)
        ("p", False, "Atom not tautology"),
        ("p -> q", False, "Not tautology"),
        ("p & ~p", False, "Contradiction"),
    ]
    
    prover = Prover(debug=debug)
    passed = 0
    failed = 0
    
    for formula_str, expected, name in test_cases:
        formula = parse_simple(formula_str)
        start = time.time()
        result = prover.prove(formula, timeout=50)
        elapsed = time.time() - start
        
        success = result is not None
        status = "✓" if success == expected else "✗"
        
        if success == expected:
            passed += 1
            print(f"  {status} {name:25} {elapsed:.3f}s - {formula_str}")
        else:
            failed += 1
            expected_str = "PROVE" if expected else "FAIL"
            actual_str = "proved" if success else "failed"
            print(f"  {status} {name:25} {elapsed:.3f}s - {formula_str} (Expected to {expected_str}, {actual_str})")
    
    print(f"\n{'='*60}")
    print(f"RESULTS: {passed}/{passed+failed} tests passed ({passed/(passed+failed)*100:.1f}%)")
    print(f"{'='*60}")
    
    return passed, failed

def benchmark_performance(repeat=5):
    """Benchmark performance on a few formulas"""
    print("\n" + "="*60)
    print("PERFORMANCE BENCHMARK")
    print("="*60)
    
    test_formulas = [
        ("p -> p", "Very simple"),
        ("(~p -> q) <-> (~q -> p)", "LCL181"),
        ("((p -> q) -> p) -> p", "Peirce"),
    ]
    
    for formula_str, name in test_formulas:
        times = []
        formula = parse_simple(formula_str)
        
        for i in range(repeat):
            prover = Prover(debug=False)
            start = time.time()
            result = prover.prove(formula, timeout=50)
            elapsed = time.time() - start
            times.append(elapsed)
        
        avg_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)
        print(f"\n  {name}:")
        print(f"    Avg: {avg_time:.4f}s, Min: {min_time:.4f}s, Max: {max_time:.4f}s (over {repeat} runs)")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", action="store_true", help="Enable debug output")
    parser.add_argument("--benchmark", action="store_true", help="Run performance benchmark")
    
    args = parser.parse_args()
    
    if args.benchmark:
        benchmark_performance()
    else:
        run_tests(debug=args.debug)