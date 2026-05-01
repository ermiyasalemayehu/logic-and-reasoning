#!/usr/bin/env python3
"""Run all tests and generate report"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

def main():
    print("\n" + "="*70)
    print(" " * 20 + "AUTOMATED REASONING PROVER - TEST SUITE")
    print("="*70)
    
    # Run simple tests
    from tests.test_simple import run_tests as run_simple
    simple_passed, simple_failed = run_simple(debug=False)
    
    # Run ILTP tests (limit to small number for quick testing)
    print("\n" + "="*70)
    print(" " * 25 + "ILTP INTEGRATION TESTS")
    print("="*70)
    
    from tests.test_iltp import test_domain
    lcl_results = test_domain("LCL", limit=10, debug=False)
    
    print("\n" + "="*70)
    print(" " * 25 + "FINAL SUMMARY")
    print("="*70)
    print(f"\n  Simple propositional tests: {simple_passed}/{simple_passed+simple_failed} passed")
    if lcl_results:
        print(f"  ILTP LCL domain: {lcl_results['proved']}/{lcl_results['proved']+lcl_results['failed']+lcl_results['timeouts']} proved")
    
    print("\n" + "="*70)

if __name__ == "__main__":
    main()