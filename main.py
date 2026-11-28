#!/usr/bin/env python3
"""Copy entry.png to the grader output directory.

No network, no time, no randomness: a plain file copy.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(os.path.join(HERE, "entry.png"), dest)
    os.chmod(dest, 0o644)


if __name__ == "__main__":
    main()
