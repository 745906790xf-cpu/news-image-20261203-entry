#!/usr/bin/env python3
"""Copy the bundled front-page poster to the make.fun output location.

The entry image is pre-rendered by render_poster.py into poster.png. This
entrypoint uses only the Python standard library, needs no network, and is
deterministic: it copies the same bytes on every run.
"""
import os
import shutil
import sys


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(out_dir, "entry.png")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "poster.png")
    if not os.path.isfile(src):
        print(f"error: poster not found at {src}", file=sys.stderr)
        print("hint: run render_poster.py first to generate it",
              file=sys.stderr)
        return 1
    dest = output_path()
    try:
        parent = os.path.dirname(os.path.abspath(dest))
        os.makedirs(parent, exist_ok=True)
        shutil.copyfile(src, dest)
        size = os.path.getsize(dest)
    except OSError as exc:
        print(f"error: could not write {dest}: {exc}", file=sys.stderr)
        return 1
    print(f"Copied {src} -> {dest} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
