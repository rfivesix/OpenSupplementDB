#!/usr/bin/env python3
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from opensupplementdb.build import build_catalog


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=Path("artifacts"))
    parser.add_argument("--version", required=True)
    parser.add_argument("--base-url", required=True)
    args = parser.parse_args()
    result = build_catalog(args.root, args.output, args.version, args.base_url)
    print(f"Built {result['substance_count']} substances and {result['source_count']} sources")


if __name__ == "__main__":
    main()
