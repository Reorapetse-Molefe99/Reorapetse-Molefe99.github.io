"""
Add a QR code that opens the website to the top-right of the CV's navy header (page 1).

    python tools/add_qr_to_cv.py <input.pdf> <output.pdf> <website>

Run it once on a CV without a QR code, after tools/add_website_to_cv.py. The QR code is drawn as
vector shapes, so it prints sharply, and it is also a clickable link in the PDF.
The original PDF is never modified. Needs: pip install pymupdf segno (not required by the website itself).
"""

import sys

import pymupdf
import segno

SIZE = 60          # white tile, in points (about 21 mm)
TOP = 11           # leaves a gap above the contact line
RIGHT = 547.3      # right-hand text margin of the CV
QUIET_ZONE = 4     # blank modules around the code, required for reliable scanning
NAVY = (18 / 255, 48 / 255, 71 / 255)

src, dst, site = sys.argv[1:4]
url = site if site.startswith("http") else f"https://{site}"

doc = pymupdf.open(src)
page = doc[0]
tile = pymupdf.Rect(RIGHT - SIZE, TOP, RIGHT, TOP + SIZE)
if page.get_text("text", clip=tile).strip() or any(tile.intersects(link["from"]) for link in page.get_links()):
    raise SystemExit("The QR code area is not empty (is there already a QR code, or has the layout changed?)")

matrix = segno.make(url, error="m", micro=False).matrix
module = SIZE / (len(matrix) + 2 * QUIET_ZONE)

page.draw_rect(tile, color=None, fill=(1, 1, 1))
shape = page.new_shape()  # one path for all modules, so no hairline gaps appear between them
for r, row in enumerate(matrix):
    for c, dark in enumerate(row):
        if dark:
            x = tile.x0 + (c + QUIET_ZONE) * module
            y = tile.y0 + (r + QUIET_ZONE) * module
            shape.draw_rect(pymupdf.Rect(x, y, x + module, y + module))
shape.finish(color=None, fill=NAVY)
shape.commit()
page.insert_link({"kind": pymupdf.LINK_URI, "uri": url, "from": tile})

doc.save(dst, garbage=3, deflate=True)
print(f"Saved {dst}  (QR code opens {url})")
