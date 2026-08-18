"""Structural validation of the assembled deck.

Checks:
  (a) BANNED TOKENS — no 'prodigy', 'genius', 'Amin' in any visible slide text
      (all shapes' text frames, including table cells), case-insensitive.
  (b) every slide has non-empty speaker notes.
  (c) count of slides containing at least one picture.
  (d) timeline strings 'June 11', 'June 27', 'July 21' appear somewhere.
  (e) 'Faisal' and 'Cody' appear; report total slide count.
Exit code 0 only if all assertions pass.
"""
import re
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

DECK = r"C:/Users/Davi/loom/video/TwoPrograms-Polygence.pptx"
# Word-boundary match so the banned name 'Amin' does not false-positive on
# ordinary words containing the substring ('laminated', 'framing', 'Naming').
BANNED = [re.compile(r"\b" + tok + r"\b", re.IGNORECASE)
          for tok in ("prodigy", "genius", "amin")]
TIMELINE = ["June 11", "June 27", "July 21"]
MENTORS = ["Faisal", "Cody"]


def shape_texts(shape):
    """Yield all visible text from a shape, recursing into groups and tables."""
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        for sub in shape.shapes:
            yield from shape_texts(sub)
        return
    if shape.has_text_frame:
        yield shape.text_frame.text
    if getattr(shape, "has_table", False) and shape.has_table:
        for row in shape.table.rows:
            for cell in row.cells:
                yield cell.text


def has_picture(shape):
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        return True
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        return any(has_picture(sub) for sub in shape.shapes)
    return False


def main():
    prs = Presentation(DECK)
    failures = []
    all_text_parts = []
    missing_notes = []
    pic_slides = 0
    banned_hits = []

    for idx, slide in enumerate(prs.slides, 1):
        slide_text = []
        for shape in slide.shapes:
            slide_text.extend(shape_texts(shape))
        joined = "\n".join(slide_text)
        all_text_parts.append(joined)

        # (a) banned tokens in visible slide text
        for pat in BANNED:
            for ln in joined.splitlines():
                if pat.search(ln):
                    banned_hits.append((idx, pat.pattern, ln.strip()))

        # (b) speaker notes
        notes = ""
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text.strip()
        if not notes:
            missing_notes.append(idx)

        # (c) pictures
        if any(has_picture(sh) for sh in slide.shapes):
            pic_slides += 1

    full_text = "\n".join(all_text_parts)
    n = len(prs.slides._sldIdLst)

    if banned_hits:
        failures.append("BANNED TOKENS found:")
        for idx, tok, ln in banned_hits:
            failures.append(f"  slide {idx}: '{tok}' in: {ln!r}")
    if missing_notes:
        failures.append(f"Slides missing speaker notes: {missing_notes}")
    missing_dates = [d for d in TIMELINE if d not in full_text]
    if missing_dates:
        failures.append(f"Timeline dates missing from deck text: {missing_dates}")
    missing_mentors = [m for m in MENTORS if m not in full_text]
    if missing_mentors:
        failures.append(f"Mentor names missing from deck text: {missing_mentors}")

    print(f"Deck: {DECK}")
    print(f"Total slides: {n}")
    print(f"Slides with at least one picture: {pic_slides}")
    print(f"Banned-token check ('prodigy'/'genius'/'Amin', case-insensitive): "
          f"{'FAIL' if banned_hits else 'PASS (zero occurrences)'}")
    print(f"Speaker notes on every slide: "
          f"{'FAIL' if missing_notes else 'PASS (all ' + str(n) + ' slides)'}")
    print(f"Timeline dates {TIMELINE}: "
          f"{'FAIL' if missing_dates else 'PASS (all present)'}")
    print(f"Mentor names {MENTORS}: "
          f"{'FAIL' if missing_mentors else 'PASS (both present)'}")

    if failures:
        print("\nFAILURES:")
        for f in failures:
            print(f)
        sys.exit(1)
    print("\nALL CHECKS PASSED")


if __name__ == "__main__":
    main()
