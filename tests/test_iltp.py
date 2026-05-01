
"""Test prover on multiple ILTP problems"""
import os
import sys
import time
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from prover.search import Prover
from parser.tptp_parser import parse_tptp

# Direct path to ILTP Problems (based on your folder structure)
ILTP_PATH = Path("/Users/Ermiyas/Desktop/logic and automated reasoning/assignment 1/ILTP-v1.1.2-firstorder/Problems")

if not ILTP_PATH.exists():
    print(f"Warning: ILTP path not found at {ILTP_PATH}")
    print("Current working directory:", Path.cwd())
    ILTP_PATH = None

def test_domain(domain="LCL", limit=10, debug=False):
    """Test all problems in a domain"""
    if ILTP_PATH is None:
        print("ILTP path not configured")
        return
    
    domain_path = ILTP_PATH / domain
    if not domain_path.exists():
        print(f"Domain {domain} not found at {domain_path}")
        return
    
    p_files = list(domain_path.glob("*.p"))[:limit]
    if not p_files:
        print(f"No .p files found in {domain_path}")
        return
    
    print(f"\n{'='*60}")
    print(f"Testing {len(p_files)} problems from {domain} domain")
    print(f"{'='*60}")
    
    prover = Prover(debug=debug)
    results = {"proved": 0, "failed": 0, "errors": 0, "timeouts": 0}
    
    for i, p_file in enumerate(p_files, 1):
        with open(p_file, 'r') as f:
            content = f.read()
        
        try:
            formula = parse_tptp(content)
            if formula is None:
                print(f"  {i:2}. ~ {p_file.name}: No conjecture found (skipping)")
                results["errors"] += 1
                continue
                        
            start = time.time()
            result = prover.prove(formula, timeout=100)
            elapsed = time.time() - start
            
            if result:
                print(f"  {i:2}. ✓ {p_file.name}: proved in {elapsed:.3f}s")
                results["proved"] += 1
            else:
                print(f"  {i:2}. ✗ {p_file.name}: failed in {elapsed:.3f}s")
                results["failed"] += 1
        except Exception as e:
            print(f"  {i:2}. ✗ {p_file.name}: Error - {str(e)[:50]}")
            results["errors"] += 1
    
    print(f"\n{'='*60}")
    print(f"Results: Proved: {results['proved']}, Failed: {results['failed']}, Errors: {results['errors']}")
    
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain", "-d", default="LCL")
    parser.add_argument("--limit", "-l", type=int, default=10)
    parser.add_argument("--debug", action="store_true")
    
    args = parser.parse_args()
    test_domain(args.domain, limit=args.limit, debug=args.debug)
