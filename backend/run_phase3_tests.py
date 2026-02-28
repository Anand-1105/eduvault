"""
Phase 3 E2E Test Runner
Executes all Phase 3B-3F tests with proper error handling
"""
import subprocess
import sys
from pathlib import Path

def run_phase3_tests():
    """Run Phase 3 E2E tests"""
    backend_dir = Path(__file__).parent
    test_file = backend_dir / "phase3_e2e_test.py"
    
    print("="*70)
    print("PHASE 3: E2E USER WORKFLOW VERIFICATION")
    print("="*70)
    print("\nPhases covered:")
    print("  3B: Document Ingestion UI - status feedback & vector sync")
    print("  3C: Core Questionnaire Flow - generate trigger & citations")
    print("  3D: Human-in-the-Loop - edit persistence & version history")
    print("  3E: Data Export - PDF/DOCX structure validation")
    print("  3F: Observability - metrics & confidence badges")
    print("\nNote: Phase 3A (Authentication) already completed")
    print("Note: File uploads are manual, testing post-upload workflows\n")
    print("="*70 + "\n")
    
    try:
        result = subprocess.run(
            [sys.executable, str(test_file)],
            cwd=str(backend_dir),
            capture_output=False,
            text=True
        )
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"\n❌ Test execution failed: {e}")
        return False

if __name__ == "__main__":
    success = run_phase3_tests()
    sys.exit(0 if success else 1)
