#!/usr/bin/env python3
"""Astral Age Sprint entrypoint (program/v1).

Copies the pre-rendered 8-still sheet (keyframes.jpg) to /output/entry.png
and prints its path. Standard library only.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))

out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
os.makedirs(os.path.dirname(out), exist_ok=True)
shutil.copyfile(os.path.join(HERE, "keyframes.jpg"), out)
print(out)
