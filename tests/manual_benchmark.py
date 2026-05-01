#!/usr/bin/env python3
"""Manual benchmark with formulas from ILTP in our syntax"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from prover.search import Prover
from parser.simple_parser import parse_simple

# Formulas extracted from ILTP LCL domain (in our simple syntax)
TEST_FORMULAS = {
    # LCL181+1.p - Propositional
    "LCL181": {
        "formula": "(~p -> q) <-> (~q -> p)",
        "expected": True,
        "domain": "LCL",
        "difficulty": "easy"
    },
    
    # Basic tautologies
    "tautology_1": {
        "formula": "p -> p",
        "expected": True,
        "domain": "basic",
        "difficulty": "easy"
    },
    
    "tautology_2": {
        "formula": "p -> (q -> p)",
        "expected": True,
        "domain": "basic",
        "difficulty": "easy"
    },
    
    "contrapositive": {
        "formula": "(p -> q) -> (~q -> ~p)",
        "expected": True,
        "domain": "basic",
        "difficulty": "easy"
    },
    
    "de_morgan_1": {
        "formula": "~(p & q) <-> (~p | ~q)",
        "expected": True,
        "domain": "basic",
        "difficulty": "medium"
    },
    
    "de_morgan_2": {
        "formula": "~(p | q) <-> (~p & ~q)",
        "expected": True,
        "domain": "basic",
        "difficulty": "medium"
    },
    
    "peirce_law": {
        "formula": "((p -> q) -> p) -> p",
        "expected": True,
        "domain": "basic",
        "difficulty": "medium"
    },
    
    "distribution": {
        "formula": "(p -> (q -> r)) -> ((p -> q) -> (p -> r))",
        "expected": True,
        "domain": "basic",
        "difficulty": "hard"
    },
    
    # Non-theorems (should fail)
    "atom_only": {
        "formula": "p",
        "expected": False,
        "domain": "basic",
        "difficulty": "easy"
    },
    
    "simple_implication": {
        "formula": "p -> q",
        "expected": False,
        "domain": "basic",
        "difficulty": "easy"
    },
    
    "contradiction": {
        "formula": "p & ~p",
        "expected": False,
        "domain": "basic",
        "difficulty": "easy"
    },
    
    "converse_implication": {
        "formula": "(p -> q) -> (q -> p)",
        "expected": False,
        "domain": "basic",
        "difficulty": "easy"
    },
}

def run_benchmark(prover_class, name, debug=False):
    """Run benchmark for a prover implementation"""
    print(f"\n{'='*60}")
    print(f"{name}")
    print(f"{'='*60}")
    
    prover = prover_class(debug=debug)
    results = {"correct": 0, "incorrect": 0, "timeouts": 0}
    details = []
    
    for test_id, test_data in TEST_FORMULAS.items():
        formula_str = test_data["formula"]
        expected = test_data["expected"]
        
        try:
            formula = parse_simple(formula_str)
            start = time.time()
            result = prover.prove(formula, timeout=50)
            elapsed = time.time() - start
            
            success = result is not None
            is_correct = (success == expected)
            
            if is_correct:
                results["correct"] += 1
                status = "✓"
            else:
                results["incorrect"] += 1
                status = "✗"
            
            details.append({
                "id": test_id,
                "status": status,
                "expected": expected,
                "got": success,
                "time": elapsed
            })
            
        except Exception as e:
            results["incorrect"] += 1
            details.append({
                "id": test_id,
                "status": "✗",
                "expected": expected,
                "got": f"Error: {str(e)[:30]}",
                "time": 0
            })
    
    # Print results
    for d in details:
        exp_str = "PROVE" if d["expected"] else "FAIL"
        got_str = str(d["got"])
        print(f"  {d['status']} {d['id']:20} {exp_str:5} -> {got_str:20} ({d['time']:.3f}s)")
    
    print(f"\n{'─'*60}")
    print(f"Summary: {results['correct']}/{len(TEST_FORMULAS)} correct ({results['correct']/len(TEST_FORMULAS)*100:.1f}%)")
    
    return results

def compare_baseline_improved():
    """Compare baseline Algorithm 2 with improved version"""
    from prover.search import Prover
    try:
        from prover.improved_search import ImprovedProver
        has_improved = True
    except ImportError:
        print("ImprovedProver not found, creating a version with simple caching...")
        # Create a simple improved version on the fly
        class SimpleImprovedProver(Prover):
            def __init__(self, debug=False):
                super().__init__(debug)
                self.cache = set()
            
            def _search(self, node, timeout, depth=0):
                seq_key = str(node.sequent)
                if seq_key in self.cache:
                    node.closed = True
                    return True
                result = super()._search(node, timeout, depth)
                if result:
                    self.cache.add(seq_key)
                return result
        
        ImprovedProver = SimpleImprovedProver
    
    print("\n" + "="*60)
    print("COMPARISON: BASELINE vs IMPROVED")
    print("="*60)
    
    baseline_results = run_benchmark(Prover, "BASELINE (Algorithm 2)", debug=False)
    improved_results = run_benchmark(ImprovedProver, "IMPROVED (with caching)", debug=False)
    
    print(f"\n{'='*60}")
    print("FINAL COMPARISON")
    print(f"{'='*60}")
    improvement = improved_results["correct"] - baseline_results["correct"]
    total_tests = len(TEST_FORMULAS)
    print(f"Baseline: {baseline_results['correct']}/{total_tests} correct ({baseline_results['correct']/total_tests*100:.1f}%)")
    print(f"Improved: {improved_results['correct']}/{total_tests} correct ({improved_results['correct']/total_tests*100:.1f}%)")
    print(f"Improvement: +{improvement} problem(s) solved")
    
    return baseline_results, improved_results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--compare", action="store_true", help="Compare baseline vs improved")
    parser.add_argument("--debug", action="store_true", help="Enable debug output")
    
    args = parser.parse_args()
    
    if args.compare:
        compare_baseline_improved()
    else:
        run_benchmark(Prover, "BASELINE (Algorithm 2)", debug=args.debug)