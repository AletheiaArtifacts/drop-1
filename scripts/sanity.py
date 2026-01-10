"""Sanity checks for Drop-01.

This is a stub. Implementation will:
- Verify vendor/qasmbench exists and contains expected dirs
- Verify pinned dependency versions
- Optional: run the same circuit twice with same seed and compare outputs
"""

from pathlib import Path

def main():
    qasmbench = Path("vendor/qasmbench")
    print("Stub: sanity.py")

    if not qasmbench.exists():
        raise SystemExit("Missing vendor/qasmbench. Add QASMBench snapshot or submodule.")
    print("Found vendor/qasmbench.")

    for d in ["small", "medium"]:
        p = qasmbench / d
        if not p.exists():
            print(f"Warning: expected {p} to exist (placeholder ok for now).")

    print("Sanity checks complete (stub).")

if __name__ == "__main__":
    main()
