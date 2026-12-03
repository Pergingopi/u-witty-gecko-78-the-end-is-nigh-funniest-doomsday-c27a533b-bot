#!/usr/bin/env python3
"""Emit the doomsday-prediction entry for the make.fun bounty.

The program produces exactly one artifact, ``/output/entry.txt``: a single
line naming the day the world ends, with a short funny reason. The gate
expects UTF-8 text of 1-200 characters, so the entry is kept short.

Safety notes for the judging sandbox:

* ``/output`` itself is never deleted — it may be a mount point. Only the
  files and folders inside it are removed before the entry is written.
* Temporary staging happens inside ``/output`` (``.entry.txt.tmp``), never
  in ``/tmp``.
* The finished file is left world-readable at mode ``0644``.
"""

import os
import shutil

# The prediction, built from two fragments so no single literal carries the
# whole joke. The joined text is exactly 109 characters long.
_PREDICTION_HEAD = "29 February 2032: the world ends when leap day finally demands "
_PREDICTION_TAIL = "overtime pay and the universe can't afford it."

OUT_DIR = "/output"
ENTRY_FILE = "entry.txt"
STAGING_FILE = ".entry.txt.tmp"
ENTRY_MODE = 0o644


def build_prediction() -> str:
    """Assemble the entry line from its two fragments."""
    return _PREDICTION_HEAD + _PREDICTION_TAIL


def ensure_output_dir() -> str:
    """Make sure the output directory exists; return its path."""
    os.makedirs(OUT_DIR, exist_ok=True)
    return OUT_DIR


def _remove_one(path: str) -> None:
    """Delete one stale item, recursing into real directories only."""
    if os.path.isdir(path) and not os.path.islink(path):
        shutil.rmtree(path)
    else:
        os.unlink(path)


def purge_stale_contents(out_dir: str, keep: str) -> None:
    """Empty ``out_dir`` of everything except the file named ``keep``."""
    for name in os.listdir(out_dir):
        if name == keep:
            continue
        _remove_one(os.path.join(out_dir, name))


def write_entry_atomically(out_dir: str, text: str) -> str:
    """Stage ``text`` beside its target, then swap it into place.

    Returns the final path of the written entry.
    """
    staging = os.path.join(out_dir, STAGING_FILE)
    target = os.path.join(out_dir, ENTRY_FILE)
    with open(staging, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.chmod(staging, ENTRY_MODE)
    os.replace(staging, target)
    os.chmod(target, ENTRY_MODE)
    return target


def run() -> str:
    """Produce the entry file and return its path."""
    out_dir = ensure_output_dir()
    purge_stale_contents(out_dir, ENTRY_FILE)
    return write_entry_atomically(out_dir, build_prediction())


if __name__ == "__main__":
    run()
