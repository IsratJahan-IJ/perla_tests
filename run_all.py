import subprocess
import sys
import os
import time

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
REPORT_PATH     = os.path.join(BASE_DIR, "report.html")
BUG_REPORT_PATH = os.path.join(BASE_DIR, "bug_report.txt")
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "screenshots")

# ── Banner ─────────────────────────────────────────────────────────────────────
def print_banner():
    print("\n" + "=" * 65)
    print("   PERLA — AUTOMATED TEST SUITE")
    print("   the ocean tears")
    print(f"   Started : {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 65)
    print("\n  Running tests for:")
    print("  ✦ Registration  (10 tests)")
    print("  ✦ Login         (10 tests)")
    print("  ✦ Profile       (8 tests)")
    print("\n" + "-" * 65 + "\n")


# ── Run Tests ──────────────────────────────────────────────────────────────────
def run_tests():
    print_banner()

    # Build pytest command
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/",                        # run all test files
        "-v",                            # verbose output
        "--tb=short",                    # short traceback on failures
        f"--html={REPORT_PATH}",         # HTML report
        "--self-contained-html",         # single file report
        "-p", "no:warnings",             # suppress warnings
    ]

    print(f"  Command: {' '.join(cmd)}\n")
    print("-" * 65 + "\n")

    start_time = time.time()
    result     = subprocess.run(cmd, cwd=BASE_DIR)
    duration   = time.time() - start_time

    # ── Summary ────────────────────────────────────────────────────────────────
    print("\n" + "=" * 65)
    print("   PERLA — TEST RUN COMPLETE")
    print(f"   Duration  : {duration:.1f} seconds")
    print(f"   HTML Report  → {REPORT_PATH}")
    print(f"   Bug Report   → {BUG_REPORT_PATH}")
    print(f"   Screenshots  → {SCREENSHOTS_DIR}/")
    print("=" * 65 + "\n")

    # ── Show screenshots saved ─────────────────────────────────────────────────
    screenshots = [
        f for f in os.listdir(SCREENSHOTS_DIR)
        if f.endswith(".png")
    ]
    if screenshots:
        print(f"  📸 {len(screenshots)} screenshot(s) captured for failed tests:")
        for s in screenshots:
            print(f"     → {s}")
        print()
    else:
        print("  📸 No screenshots — all tests passed!\n")

    # ── Exit with pytest exit code ─────────────────────────────────────────────
    return result.returncode


# ── Entry Point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    exit_code = run_tests()
    sys.exit(exit_code)