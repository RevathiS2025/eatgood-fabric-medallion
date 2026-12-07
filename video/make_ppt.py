"""PowerPoint version of the walkthrough video: same slides as pictures, their text in the speaker notes.
Run from the repo root:  python video/make_ppt.py     Needs: pip install python-pptx pillow imageio-ffmpeg
"""
import io, os
from PIL import ImageDraw
from pptx import Presentation
from pptx.util import Emu
import make_video as v

drawn = []
_text = ImageDraw.ImageDraw.text
def record(self, xy, text, *a, **k):
    drawn.append(str(text))
    return _text(self, xy, text, *a, **k)
ImageDraw.ImageDraw.text = record

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 16:9
for i, (section, colour, title, build, _) in enumerate(v.SLIDES):
    drawn.clear()
    canvas = v.base(i, section, colour, title)
    for item in build():
        v.composite(canvas, item)
    png = io.BytesIO(); canvas.convert("RGB").save(png, "PNG"); png.seek(0)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    pic = slide.shapes.add_picture(png, 0, 0, prs.slide_width, prs.slide_height)
    notes = "\n".join(t for t in drawn if not t.isdigit())
    pic._element.nvPicPr.cNvPr.set("descr", notes)  # alt text for screen readers
    slide.notes_slide.notes_text_frame.text = notes

out = os.path.join(v.ROOT, "docs", "eatgood_walkthrough.pptx")
prs.save(out)
assert len(Presentation(out).slides) == len(v.SLIDES)
print("saved", out, len(v.SLIDES), "slides,", round(os.path.getsize(out) / 1e6, 2), "MB")
