"""Test only known theorem files from ILTP"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from prover.search import Prover
from parser.tptp_parser import parse_tptp

# Known theorem files from LCL domain
THEOREMS = [
    "LCL181+1.p",
    "LCL230+1.p",
    # Add more as you find them that work
]

ILTP_PATH = Path("/Users/Ermiyas/Desktop/logic and automated reasoning/assignment 1/ILTP-v1.1.2-firstorder/Problems/LCL")

def test_theorems():
    print("\n" + "="*60)
    print("Testing Known ILTP Theorems")
    print("="*60)
    
    prover = Prover(debug=False)
    results = {"proved": 0, "failed": 0}
    
    for theorem_file in THEOREMS:
        filepath = ILTP_PATH / theorem_file
        if not filepath.exists():
            print(f"  ~ {theorem_file}: Not found")
            continue
        
        with open(filepath, 'r') as f:
            content = f.read()
        
        formula = parse_tptp(content)
        if formula is None:
            print(f"  ~ {theorem_file}: Could not parse")
            continue
        
        start = time.time()
        result = prover.prove(formula)
        elapsed = time.time() - start
        
        if result:
            print(f"  ✓ {theorem_file}: proved in {elapsed:.3f}s")
            results["proved"] += 1
        else:
            print(f"  ✗ {theorem_file}: failed in {elapsed:.3f}s")
            results["failed"] += 1
    
    print(f"\n{'─'*60}")
    print(f"Results: {results['proved']}/{results['proved']+results['failed']} proved")
    print(f"Success rate: {results['proved']/(results['proved']+results['failed'])*100:.1f}%")

if __name__ == "__main__":
    test_theorems()