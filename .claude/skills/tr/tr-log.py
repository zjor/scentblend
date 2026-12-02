#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Append a translation to ~/.gt/words.csv — the history file of the retired
Go translator (gt). Format is byte-compatible with its history.Store():
word and translations are always double-quoted, '"' escaped as '""'.

Always exits 0: a logging failure must never surface as a translation failure.
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

HEADER = "timestamp,from,to,word,translations\n"


def escape(value: str) -> str:
    return value.replace('"', '""')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from", dest="src", required=True,
                        help="source language code, e.g. en")
    parser.add_argument("--to", dest="dst", required=True,
                        help="target language code, e.g. ru")
    parser.add_argument("--word", required=True,
                        help="the translated word or phrase")
    parser.add_argument("--translations", required=True,
                        help="comma-joined translations, ranked")

    try:
        args = parser.parse_args()
    except SystemExit:
        print("Warning: could not log translation: invalid arguments", file=sys.stderr)
        sys.exit(0)

    try:
        history_dir = Path.home() / ".gt"
        history_dir.mkdir(parents=True, mode=0o755, exist_ok=True)
        history_file = history_dir / "words.csv"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        row = (f'{timestamp},{args.src},{args.dst},'
               f'"{escape(args.word)}","{escape(args.translations)}"\n')
        is_new = not history_file.exists()
        with history_file.open("a", encoding="utf-8") as f:
            if is_new:
                f.write(HEADER)
            f.write(row)
    except Exception as e:
        print(f"Warning: could not log translation: {e}", file=sys.stderr)
    sys.exit(0)


if __name__ == "__main__":
    main()
