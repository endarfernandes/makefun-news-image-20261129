"""Entrypoint: copy the rendered entry.png to the output directory.

Standard library only, no network, no randomness. The program runs twice
and both runs must write identical bytes; copying a fixed file guarantees
that. A size gate reports to stderr if the image ever exceeds the 1 MiB
cap from the competition rules.
"""
import os
import shutil
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
LIMIT = 1048576


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    size = os.path.getsize(SRC)
    if size > LIMIT:
        print("entry.png is %d bytes, over the 1048576-byte cap" % size,
              file=sys.stderr)
        sys.exit(1)
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(SRC, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
