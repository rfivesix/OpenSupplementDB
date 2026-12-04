#!/usr/bin/env python3
"""Validate all source records without modifying the repository."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from opensupplementdb.catalog import CatalogError, load_catalog


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        catalog = load_catalog(args.root)
    except CatalogError as exc:
        print(f"Validation failed: {exc}", file=sys.stderr)
        return 1
    print("Validated " + ", ".join(f"{len(records)} {kind}" for kind, records in catalog.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
