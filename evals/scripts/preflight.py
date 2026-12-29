"""Exit 0 when $SCAN_SECRET is non-empty; otherwise print one ::error:: line naming the harness,
the secret's name and the reseed doc. Never prints a value."""

import os
import sys


def main(harness, name):
    if os.environ.get("SCAN_SECRET", ""):
        return 0
    print(f"::error::{harness} secret {name} is empty; see evals/RESEED.md")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
