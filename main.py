#!/usr/bin/env python3
"""Entrypoint for the news-image entry.

Copies the poster image (poster.png, in this same directory) to
/output/entry.png. Standard library only, no network, deterministic:
the same input bytes always produce the same output bytes.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "poster.png")
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    with open(dst, "wb") as f:
        f.write(data)
    print("wrote", dst, len(data), "bytes")


if __name__ == "__main__":
    main()
