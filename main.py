# Astral Age pilot entrypoint: copy the 8-still sheet to the output dir.
import os
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keyframes.jpg")
OUT_DIR = os.environ["MAKEFUN_OUTPUT_DIR"]
os.makedirs(OUT_DIR, exist_ok=True)
out = os.path.join(OUT_DIR, "entry.png")
shutil.copyfile(SRC, out)
print(out)
