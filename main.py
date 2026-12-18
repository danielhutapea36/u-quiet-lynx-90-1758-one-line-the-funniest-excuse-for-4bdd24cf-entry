#!/usr/bin/env python3
"""One-line excuse for being late to work.

Prints a single funny excuse line and writes it to the harness output
path. The line is a fixed, deterministic string: the alarm clock quit
its job overnight and left a resignation note on the pillow.

The program takes no input and has no randomness, so every run
produces exactly the same single line on stdout and in the file.
"""

import argparse
import os
import sys

EXCUSE = "Sorry I'm late, my alarm clock quit this morning and left a resignation note on my pillow."


def validate(text: str) -> bool:
    """Return True when *text* is a single non-empty line of 1-140 chars."""
    if not isinstance(text, str):
        return False
    if not text.strip():
        return False
    if len(text) < 1 or len(text) > 140:
        return False
    if "\n" in text or "\r" in text:
        return False
    return True


def resolve_output_path(cli_path=None) -> str:
    """Pick the output file path from the CLI, env, or default location."""
    if cli_path:
        return cli_path
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return os.path.join(env_dir, "entry.txt")
    return "/output/entry.txt"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Print the one-line excuse.")
    parser.add_argument("output", nargs="?", default=None,
                        help="output file path")
    parser.add_argument("--output", dest="output_flag", default=None,
                        help="output file path")
    args = parser.parse_args(argv)

    if not validate(EXCUSE):
        print("error: excuse failed validation", file=sys.stderr)
        return 1

    path = resolve_output_path(args.output_flag or args.output)
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(EXCUSE + "\n")

    print(EXCUSE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
