"""Assemble the full deck from independent section modules.

Imports every sections/sec_*.py in sorted filename order, calls build() on each,
then saves the combined presentation. Sections share the single deckkit.prs
Presentation instance and must never call prs.save() themselves.
"""
import importlib
import os
import sys

ASSETS = r"C:/Users/Davi/loom/video/pptx_assets"
SECTIONS = os.path.join(ASSETS, "sections")
OUT = r"C:/Users/Davi/loom/video/TwoPrograms-Polygence.pptx"

sys.path.insert(0, ASSETS)
sys.path.insert(0, SECTIONS)

import deckkit  # noqa: E402  (must come after sys.path setup)


def main():
    names = sorted(
        f[:-3] for f in os.listdir(SECTIONS)
        if f.startswith("sec_") and f.endswith(".py")
    )
    for name in names:
        before = len(deckkit.prs.slides._sldIdLst)
        mod = importlib.import_module(name)
        mod.build()
        after = len(deckkit.prs.slides._sldIdLst)
        print(f"  {name}: +{after - before} slides (total {after})")
    deckkit.prs.save(OUT)
    print(f"Saved {OUT} with {len(deckkit.prs.slides._sldIdLst)} slides.")


if __name__ == "__main__":
    main()
