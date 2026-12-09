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

# last slide is real text (selectable, copyable, clickable) for people who read the deck instead of watching the video
from pptx.util import Pt
from pptx.dml.color import RGBColor
slide = prs.slides.add_slide(prs.slide_layouts[6])
box = slide.shapes.add_textbox(Emu(500000), Emu(350000), Emu(11200000), Emu(6200000)).text_frame
box.word_wrap = True
LINES = [
    ("Copy and paste: setup (Windows)", None, True),
    ("irm https://claude.ai/install.ps1 | iex", None, False),
    ("pip install ms-fabric-cli      (Python 3.10 to 3.14)", None, False),
    ("az login", None, False),
    ("fab auth login", None, False),
    ("claude mcp add fabric -- cmd /c npx -y @microsoft/fabric-mcp@latest server start --mode all", None, False),
    ("claude mcp list", None, False),
    ("Also install: Node.js 22 or newer, Azure CLI. Optional: VS Code, Git for Windows, GitHub CLI.", None, False),
    ("Links", None, True),
    ("This project: https://github.com/RevathiS2025/eatgood-fabric-medallion", "https://github.com/RevathiS2025/eatgood-fabric-medallion", False),
    ("Install Claude Code: https://code.claude.com/docs/en/setup", "https://code.claude.com/docs/en/setup", False),
    ("Fabric CLI: https://pypi.org/project/ms-fabric-cli/", "https://pypi.org/project/ms-fabric-cli/", False),
    ("Fabric MCP server: https://github.com/microsoft/mcp/blob/main/servers/Fabric.Mcp.Server/README.md",
     "https://github.com/microsoft/mcp/blob/main/servers/Fabric.Mcp.Server/README.md", False),
    ("Fabric licences: https://learn.microsoft.com/fabric/enterprise/licenses", "https://learn.microsoft.com/fabric/enterprise/licenses", False),
]
for i, (text, link, head) in enumerate(LINES):
    p = box.paragraphs[0] if i == 0 else box.add_paragraph()
    r = p.add_run(); r.text = text
    r.font.size = Pt(24 if head else 16); r.font.bold = head
    r.font.name = "Consolas" if text.startswith(("irm", "pip", "az ", "fab ", "claude")) else "Segoe UI"
    if link: r.hyperlink.address = link
    p.space_after = Pt(10 if head else 6)
slide.notes_slide.notes_text_frame.text = "Setup commands and links as selectable text."

out = os.path.join(v.ROOT, "docs", "eatgood_walkthrough.pptx")
prs.save(out)
assert len(Presentation(out).slides) == len(v.SLIDES) + 1
print("saved", out, len(v.SLIDES), "slides,", round(os.path.getsize(out) / 1e6, 2), "MB")
