"""Build the walkthrough video: animated point-by-point slides, original music, subtitles.srt.
Run from the repo root:  python video/make_video.py            (video)
                         python video/make_video.py --preview  (one PNG per slide in video/frames)
Needs: pip install pillow imageio-ffmpeg
"""
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 24
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "video")
BG, INK, GREY, BLUE, LINE, SOFT = "#F7F9FC", "#0F172A", "#475569", "#2563EB", "#E2E8F0", "#EAF1FF"
BRONZE, SILVER, GOLD, GREEN, PURPLE, RED = "#A0622D", "#64748B", "#B7860B", "#15803D", "#6D28D9", "#DC2626"

_fonts = {}
def font(size, kind="regular"):
    if (size, kind) not in _fonts:
        name = {"regular": "segoeui.ttf", "bold": "segoeuib.ttf", "semi": "seguisb.ttf", "mono": "consola.ttf"}[kind]
        _fonts[size, kind] = ImageFont.truetype(name, size)
    return _fonts[size, kind]

_probe = ImageDraw.Draw(Image.new("RGB", (4, 4)))
def wrap(text, f, width):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if _probe.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = word
    return lines + [cur]

# ---------- items: each is (RGBA image, x, y); a slide's items appear one after another ----------
def layer(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def card(w, h, fill="white", outline=LINE, radius=18, s=14):
    im, _ = layer(w + 2 * s, h + 2 * s)
    sh, sd = layer(*im.size)
    sd.rounded_rectangle((s, s + 5, s + w, s + h + 5), radius, fill=(15, 23, 42, 28))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s / 2)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((s, s, s + w, s + h), radius, fill=fill, outline=outline, width=2)
    return im, d, s

def point(text, width, size, color, mark):
    f = font(size)
    lines = wrap(text, f, width - 70)
    lh = int(size * 1.38)
    im, d = layer(width, lh * len(lines) + 10)
    cy = lh // 2 + 3
    d.ellipse((4, cy - 17, 38, cy + 17), fill=color)
    if mark:
        d.text((21, cy - 1), mark, font=font(20, "bold"), fill="white", anchor="mm")
    else:
        d.line([(13, cy), (19, cy + 7), (30, cy - 7)], fill="white", width=4, joint="curve")
    for i, ln in enumerate(lines):
        d.text((62, i * lh), ln, font=f, fill=INK)
    return im

def column(points, x, y, width, size=36, gap=24, color=BLUE, number_from=0):
    items = []
    for i, p in enumerate(points):
        im = point(p, width, size, color, str(number_from + i) if number_from else "")
        items.append((im, x, y)); y += im.height + gap
    return items

def picture(path, box_):
    """screenshot in a white framed card, fitted and centred inside box_ = (x, y, w, h)"""
    x, y, bw, bh = box_
    p = Image.open(os.path.join(ROOT, path)).convert("RGB")
    r = min((bw - 24) / p.width, (bh - 24) / p.height)
    p = p.resize((int(p.width * r), int(p.height * r)), Image.LANCZOS)
    im, _, s = card(p.width + 24, p.height + 24)
    im.paste(p, (s + 12, s + 12))
    return (im, x + (bw - p.width - 24) // 2 - s, y + (bh - p.height - 24) // 2 - s)

def box(x, y, w, h, title, sub="", color=BLUE, tsize=34, ssize=25):
    im, d, s = card(w, h)
    d.rounded_rectangle((s, s, s + w, s + 10), 5, fill=color)
    sl = wrap(sub, font(ssize), w - 36) if sub else []
    ty = s + (h - tsize * 1.4 - len(sl) * ssize * 1.35) / 2 + 4
    d.text((s + w / 2, ty), title, font=font(tsize, "bold"), fill=INK, anchor="ma")
    for i, ln in enumerate(sl):
        d.text((s + w / 2, ty + tsize * 1.45 + i * ssize * 1.35), ln, font=font(ssize), fill=GREY, anchor="ma")
    return (im, x - s, y - s)

def arrow(x0, y0, x1, y1, color="#94A3B8"):
    minx, miny = min(x0, x1) - 20, min(y0, y1) - 20
    im, d = layer(int(abs(x1 - x0)) + 40, int(abs(y1 - y0)) + 40)
    a, b = (x0 - minx, y0 - miny), (x1 - minx, y1 - miny)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    d.line([a, (b[0] - 10 * math.cos(ang), b[1] - 10 * math.sin(ang))], fill=color, width=6)
    d.polygon([b] + [(b[0] - 20 * math.cos(ang + s), b[1] - 20 * math.sin(ang + s)) for s in (0.45, -0.45)], fill=color)
    return (im, int(minx), int(miny))

def code(x, y, w, comment, cmd):
    f = font(30, "mono")
    lines = wrap(cmd, f, w - 70)
    h = 66 + 40 * len(lines)
    im, d, s = card(w, h, fill=INK, outline=INK, radius=14)
    d.text((s + 30, s + 14), "# " + comment, font=font(24, "mono"), fill="#94A3B8")
    for i, ln in enumerate(lines):
        d.text((s + 30, s + 52 + 40 * i), ln, font=f, fill="#E2E8F0")
    return (im, x - s, y - s), h

def note(text, y, color=BLUE, size=32):
    f = font(size, "semi")
    lines = wrap(text, f, 1640)
    lh = int(size * 1.4)
    im, d = layer(1760, lh * len(lines) + 44)
    d.rounded_rectangle((0, 0, 1759, im.height - 1), 16, fill=SOFT)
    d.rounded_rectangle((0, 0, 12, im.height - 1), 6, fill=color)
    for i, ln in enumerate(lines):
        d.text((880, 22 + i * lh), ln, font=f, fill=INK, anchor="ma")
    return (im, 80, y)

def centred(y, h, *lines):
    """lines = (text, size, kind, colour, offset)"""
    im, d = layer(1760, h)
    for text, size, kind, colour, off in lines:
        d.text((880, off), text, font=font(size, kind), fill=colour, anchor="ma")
    return (im, 80, y)

# ---------- slides ----------
def slide_title():
    items = [centred(220, 230, ("A sales pipeline in Microsoft Fabric", 84, "bold", INK, 0), ("built with Claude Code", 66, "semi", BLUE, 120)),
             centred(540, 150, ("Revathi Sankar", 54, "bold", INK, 0), ("MS Fabric  ·  Claude Code  ·  Fabric MCP server  ·  Azure CLI", 34, "regular", GREY, 80))]
    for i, (t, s, c) in enumerate([("Bronze", "raw", BRONZE), ("Silver", "clean", SILVER), ("Gold", "ready to report", GOLD), ("Power BI", "the report", BLUE)]):
        items.append(box(250 + i * 370, 780, 310, 140, t, s, c))
    return items

def slide_how():
    items = [box(80, 430, 300, 220, "Me", "ask in plain English and review the plan", PURPLE),
             arrow(395, 540, 495, 540),
             box(510, 430, 340, 220, "Claude Code", "plans, writes code, runs it, checks it", BLUE)]
    for i, (t, s) in enumerate([("Fabric MCP server", "lets Claude work with Fabric items"),
                                ("Fabric CLI (fab)", "upload, import, export, run"),
                                ("Azure CLI (az)", "sign in; pause and resume capacity")]):
        y = 250 + i * 215
        items += [arrow(865, 540, 995, y + 85), box(1010, y, 440, 170, t, s, BLUE, 32, 24)]
    items += [arrow(1465, 540, 1545, 540), box(1560, 410, 280, 260, "Fabric", "your workspace, running in Azure", GREEN, 36)]
    items.append(note("My rule: I review every plan and approve it before anything is built.", 910))
    return items

def slide_install():
    rows = [("Claude Code", "irm https://claude.ai/install.ps1 | iex"), ("Node.js 22 or newer", "runs the Fabric MCP server (npx)"),
            ("Python 3.10 to 3.14", "for the Fabric CLI (3.15 is not supported)"), ("Fabric CLI", "pip install ms-fabric-cli"),
            ("Azure CLI", "sign in to Azure; pause the capacity"), ("Fabric MCP server", "nothing to install: npx fetches it")]
    items = []
    for i, (t, s) in enumerate(rows):
        x, y = 80 + (i % 2) * 900, 230 + (i // 2) * 160
        im, d, p = card(860, 132)
        d.ellipse((p + 26, p + 36, p + 86, p + 96), fill=BLUE)
        d.text((p + 56, p + 65), str(i + 1), font=font(28, "bold"), fill="white", anchor="mm")
        d.text((p + 112, p + 20), t, font=font(36, "bold"), fill=INK)
        d.text((p + 112, p + 76), s, font=font(26), fill=GREY)
        items.append((im, x - p, y - p))
    items.append(note("Optional: VS Code, Git for Windows (recommended), GitHub CLI (to publish). Accounts and licences are on the slide before.", 760))
    return items

def slide_accounts():
    return column([
        "Claude: a paid plan (Pro, Max, Team, Enterprise) or a Console account; the free plan has no Claude Code",
        "Microsoft: a work or school (Entra) account; a plain Gmail address cannot sign in to Fabric",
        "Azure subscription with a Fabric capacity (billed while it runs; pause it) or the 60-day Fabric trial",
        "A Fabric admin has switched on \"Users can create Fabric items\"",
        "Power BI Pro, PPU or trial licence to create and view reports on a capacity smaller than F64",
        "Workspace admin role, to change the workspace Spark settings",
    ], 120, 230, 1680, 34, 30, PURPLE, 1)

def slide_connect():
    items, y = [], 230
    for c, cmd in [("1. sign in to Azure", "az login"),
                   ("2. sign in to Fabric", "fab auth login"),
                   ("3. give Claude the Fabric MCP server (Windows)", "claude mcp add fabric -- cmd /c npx -y @microsoft/fabric-mcp@latest server start --mode all"),
                   ("4. check that it says Connected", "claude mcp list")]:
        it, h = code(80, y, 1760, c, cmd); items.append(it); y += h + 34
    items.append(note("Never put a password, key or token in a project file.", y + 30))
    return items

def slide_concepts():
    rows = [("Capacity", "the compute you pay for; pause it when idle", PURPLE), ("Workspace", "the project folder that holds all items", PURPLE),
            ("OneLake", "one storage place for all the data", BLUE), ("Lakehouse", "files and Delta tables together", BLUE),
            ("Notebook", "Spark code that moves and cleans data", GREEN), ("Pipeline", "runs the notebooks in order", GREEN),
            ("Semantic model", "tables, relationships and measures", GOLD), ("Report", "the Power BI page people read", GOLD)]
    items = [box(80 + (i % 4) * 450, 260 + (i // 4) * 310, 410, 260, t, s, c, 36, 28) for i, (t, s, c) in enumerate(rows)]
    items.append(note("Files → lakehouse → notebooks → semantic model → report, run by a pipeline.", 900))
    return items

def slide_business():
    return column([
        "Eat Good is a cloud kitchen company: 75 kitchens",
        "Cities: Mumbai, Bengaluru, Hyderabad and Chennai",
        "Orders come from its own app, Swiggy and Zomato",
        "Finance needs one trusted number for sales",
        "Revenue = food sales of delivered orders, before discount (no fees, no tips)",
        "Goal: a daily pipeline and a one-page sales report",
    ], 200, 260, 1520, 44, 44)

def slide_data():
    items = [picture("eatgood_erd.png", (610, 215, 1250, 790))]
    for i, (t, n) in enumerate([("orders", "343,986"), ("order_lines", "864,535"), ("menu_items", "399"),
                                ("kitchens", "75"), ("cities", "4"), ("channels", "3")]):
        im, d, s = card(480, 92)
        d.text((s + 28, s + 46), t, font=font(34, "bold"), fill=INK, anchor="lm")
        d.text((s + 452, s + 46), n, font=font(34), fill=BLUE, anchor="rm")
        items.append((im, 80 - s, 230 + i * 112 - s))
    im, d = layer(520, 100)
    d.text((0, 0), "Rows in the first data file.\nSQLite files, synthetic data.", font=font(28), fill=GREY, spacing=10)
    items.append((im, 80, 920))
    return items

def slide_messy():
    items = column(["The same order arrives more than once (1,370 ids appear twice)",
                    "Orders arrive late, sometimes days later",
                    "City names are typed by hand: Bombay, BLR, HYD, Bangalore",
                    "871 order lines have no amount"], 80, 270, 850, 38, 60, RED, 1)
    items += column(["284 order lines have a negative quantity",
                     "Money is stored in paise, not rupees",
                     "A dish removed from the menu is still on old orders",
                     "An order's total does not always match its lines"], 990, 270, 850, 38, 60, RED, 5)
    items.append(note("Write these business rules down before writing any code.", 900))
    return items

def slide_medallion():
    items = []
    for i, (t, s, c) in enumerate([("Source", "SQLite .db files", GREY), ("Bronze", "the raw data, as it came", BRONZE),
                                   ("Silver", "cleaned, one copy, business rules applied", SILVER), ("Gold", "star schema, ready for reporting", GOLD)]):
        x = 80 + i * 462
        if i: items.append(arrow(x - 80, 460, x - 10, 460))
        items.append(box(x, 320, 374, 280, t, s, c, 46, 30))
    items += column(["Each layer has its own lakehouse: lh_bronze, lh_silver, lh_gold",
                     "A mistake in cleaning never damages the raw copy",
                     "Every notebook ends with a check that prints PASS or FAIL"], 320, 700, 1400, 36, 22)
    return items

def stack(img, points, color):
    """wide screenshot on top, points in two columns underneath"""
    half = (len(points) + 1) // 2
    return ([picture(img, (80, 195, 1760, 440))]
            + column(points[:half], 80, 668, 860, 32, 22, color)
            + column(points[half:], 980, 668, 860, 32, 22, color))

def split(img, points, color):
    """points on the left, screenshot on the right"""
    return [picture(img, (780, 220, 1080, 780))] + column(points, 80, 250, 670, 34, 34, color)

def slide_bronze():
    return stack("docs/shots/bronze_files.png", [
        "Upload the .db files to lh_bronze, folder Files/source",
        "nb_01_bronze takes the newest file and copies it to local disk (SQLite needs that)",
        "Four small tables are replaced on every run",
        "orders and order_lines add only rows newer than the last _loaded_at",
        "Every row is stamped with _ingested_at",
        "Check: row counts in bronze equal the .db file",
    ], BRONZE)

def slide_silver():
    return stack("docs/shots/silver_rejects.png", [
        "One copy of each order: the newest _loaded_at wins",
        "Every city spelling maps to one of the four real cities",
        "Paise become rupees, with exact decimals",
        "Junk lines go to silver_rejects with the reason, never deleted",
        "A removed dish is shown as \"Unknown item\" and its money is kept",
        "Check: kept + rejected lines = bronze lines, to the paisa",
    ], SILVER)

def slide_gold():
    return stack("docs/shots/gold_fact_sales.png", [
        "fact_sales: one row per dish line of a delivered order",
        "Dimensions: date, kitchen, channel and menu item",
        "Revenue comes from the order lines, not the order's total",
        "Later runs rebuild only the dates that changed",
        "Cancelled orders are left out",
        "Check: gold revenue = silver delivered revenue",
    ], GOLD)

def slide_model():
    items = column([
        "sm_eatgood_sales reads the gold tables directly (Direct Lake)",
        "Star schema: one fact table, four dimensions",
        "Measures: Revenue, Delivered orders, Avg order value, Items per order",
        "Each is compared with the same days of the previous month",
        "Define a number once, use it everywhere",
    ], 80, 250, 670, 34, 34, PURPLE)
    items.append(box(1170, 500, 340, 200, "fact_sales", "quantity, revenue", PURPLE, 40, 28))
    for x, y, t, sub, ax, ay, bx, by in [(1170, 220, "dim_date", "day, month", 1340, 385, 1340, 492),
                                         (1170, 820, "dim_menu_item", "dish, menu line", 1340, 815, 1340, 710),
                                         (790, 520, "dim_kitchen", "kitchen, city", 1095, 600, 1162, 600),
                                         (1580, 520, "dim_channel", "app, Swiggy, Zomato", 1572, 600, 1518, 600)]:
        w = 300 if x in (790, 1580) else 340
        items += [box(x, y, w if x != 1580 else 280, 160, t, sub, GOLD, 34, 24), arrow(ax, ay, bx, by)]
    return items

def slide_report():
    return split("docs/report_oct2026.png", [
        "One page, built from a mockup",
        "Slicers for Month and City",
        "4 KPI cards with ▲ ▼ against the previous month",
        "Daily revenue with a 7-day average line",
        "Cities, channels and menu items, sorted by revenue",
    ], BLUE)

def slide_pipeline():
    return stack("docs/shots/pipeline_canvas.png", [
        "pl_daily runs bronze, then silver, then gold",
        "A step starts only if the one before succeeded",
        "Turn on high concurrency for pipelines in Spark settings",
        "Give all three steps the same session tag: one Spark session",
        "This avoids HTTP 430 (too many requests) on a small capacity",
        "The notebooks must share the same default lakehouse",
    ], GREEN)

def slide_run():
    return split("docs/shots/pipeline_run.png", [
        "All three steps succeeded",
        "Bronze: 1 min 45 s",
        "Silver: 1 min 37 s",
        "Gold: 1 min 21 s",
        "Whole pipeline: 4 min 55 s",
        "Pause the capacity when you finish, to stop paying for it",
    ], GREEN)

def slide_finance():
    items = []
    for i, (label, n, c) in enumerate([("Revenue in our model", "₹178,157,138.38", GREEN), ("Revenue in Finance's books", "₹178,157,138.38", GREEN),
                                       ("Delivered orders in our model", "358,151", RED), ("Delivered orders in Finance's books", "358,320", RED)]):
        items.append(box(80 + (i % 2) * 900, 240 + (i // 2) * 210, 860, 170, n, label, c, 54, 28))
    items += column(["Revenue matches to the paisa",
                     "169 orders differ: every line in them is junk, so they leave the model and add no money",
                     "Always reconcile with Finance, and explain every gap"], 200, 690, 1520, 36, 22)
    return items

def slide_takeaways():
    items = column(["Write the business rules down first",
                    "Keep the raw data untouched (bronze)",
                    "Keep rejected rows, with the reason",
                    "End every notebook with PASS or FAIL",
                    "Review the AI's plan before it builds",
                    "Check your totals against an independent source"], 380, 210, 1300, 40, 22, BLUE, 1)
    items.append(centred(800, 130, ("Revathi Sankar", 52, "bold", BLUE, 0), ("Thank you for watching", 32, "regular", GREY, 76)))
    items.append(centred(960, 60, ("github.com/RevathiS2025/eatgood-fabric-medallion", 32, "semi", INK, 0)))
    return items

# (section, colour, title, builder, seconds)
SLIDES = [
    ("", BLUE, "", slide_title, 7),
    ("SETUP", PURPLE, "How this was built", slide_how, 11),
    ("SETUP", PURPLE, "Before you start: accounts and licences", slide_accounts, 13),
    ("SETUP", PURPLE, "What to install", slide_install, 11),
    ("SETUP", PURPLE, "Connect Claude to Fabric", slide_connect, 11),
    ("FABRIC BASICS", BLUE, "Microsoft Fabric in one picture", slide_concepts, 12),
    ("THE PROBLEM", BLUE, "The business and the goal", slide_business, 10),
    ("THE DATA", BLUE, "Six source tables", slide_data, 11),
    ("THE DATA", RED, "What is messy in it", slide_messy, 12),
    ("DESIGN", BLUE, "Medallion architecture", slide_medallion, 10),
    ("BRONZE", BRONZE, "Bronze: land the raw data", slide_bronze, 12),
    ("SILVER", SILVER, "Silver: clean it", slide_silver, 12),
    ("GOLD", GOLD, "Gold: shape it for reporting", slide_gold, 11),
    ("MODEL", PURPLE, "The semantic model", slide_model, 10),
    ("REPORT", BLUE, "The Power BI report", slide_report, 10),
    ("AUTOMATE", GREEN, "One pipeline, one Spark session", slide_pipeline, 12),
    ("AUTOMATE", GREEN, "The run", slide_run, 8),
    ("PROOF", GREEN, "Checking against Finance", slide_finance, 11),
    ("TAKEAWAYS", BLUE, "What you can reuse", slide_takeaways, 11),
]

def base(i, section, color, title):
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 10), fill=color)
    if title:
        f = font(24, "bold")
        d.rounded_rectangle((80, 38, 80 + d.textlength(section, font=f) + 36, 78), 20, fill=color)
        d.text((98, 58), section, font=f, fill="white", anchor="lm")
        d.text((80, 90), title, font=font(60, "bold"), fill=INK)
    seg = (1760 - (len(SLIDES) - 1) * 8) / len(SLIDES)
    for k in range(len(SLIDES)):
        x = 80 + k * (seg + 8)
        d.rounded_rectangle((x, 1052, x + seg, 1060), 4, fill=color if k <= i else LINE)
    return im

def composite(canvas, item, alpha=1.0, dy=0):
    im, x, y = item
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    y += dy
    canvas.alpha_composite(im, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))

def check_bounds(i, items):
    for im, x, y in items:
        bb = im.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox()
        if bb and (x + bb[0] < 0 or x + bb[2] > W or y + bb[1] < 0 or y + bb[3] > 1046):
            print(f"WARNING slide {i + 1}: item out of bounds {(x + bb[0], y + bb[1], x + bb[2], y + bb[3])}")

def srt_t(s):
    return f"{s // 3600:02}:{s % 3600 // 60:02}:{s % 60:02},000"

def main(preview=False):
    built = [(base(i, sec, col, title), b(), secs) for i, (sec, col, title, b, secs) in enumerate(SLIDES)]
    for i, (_, items, _) in enumerate(built):
        check_bounds(i, items)
    total = sum(s for _, _, s in built)
    if preview:
        fr = os.path.join(OUT, "frames"); os.makedirs(fr, exist_ok=True)
        for f in os.listdir(fr): os.remove(os.path.join(fr, f))
        for i, (bg, items, _) in enumerate(built):
            c = bg.copy()
            for it in items: composite(c, it)
            c.convert("RGB").save(os.path.join(fr, f"slide{i + 1:02}.png"))
        print("preview:", len(built), "slides,", total, "s"); return

    srt, t = [], 0
    for i, (_, _, title, _, secs) in enumerate(SLIDES):
        text = title or "A sales pipeline in Microsoft Fabric, built with Claude Code. Revathi Sankar"
        srt.append(f"{i + 1}\n{srt_t(t)} --> {srt_t(t + secs)}\n{text}\n"); t += secs
    open(os.path.join(OUT, "subtitles.srt"), "w", encoding="utf-8").write("\n".join(srt))

    import make_music
    wav = make_music.make(total)
    mp4 = os.path.join(OUT, "eatgood_walkthrough_music.mp4")
    ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
    previous = None
    fade, rise = FPS // 2, int(0.45 * FPS)
    for bg, items, secs in built:
        n = secs * FPS
        # items arrive within the first 60% of the slide, then it holds still for reading
        step = min(int(1.1 * FPS), max(3, int(n * 0.6) // len(items)))
        done, shown, held = bg.copy(), 0, None
        for k in range(n):
            while shown < len(items) and k >= fade + shown * step + rise:
                composite(done, items[shown]); shown += 1; held = None
            moving = [j for j in range(shown, len(items)) if k >= fade + j * step]
            if k >= fade and not moving:
                if held is None: held = done.convert("RGB").tobytes()
                ff.stdin.write(held); continue
            c = done.copy()
            for j in moving:
                p = min(1.0, (k - fade - j * step + 1) / rise)
                composite(c, items[j], p, int(26 * (1 - p) ** 2))
            rgb = c.convert("RGB")
            if previous is not None and k < fade:
                rgb = Image.blend(previous, rgb, (k + 1) / fade)
            ff.stdin.write(rgb.tobytes())
        previous = done.convert("RGB")
    ff.stdin.close()
    assert ff.wait() == 0, "ffmpeg failed"
    print("done", mp4, f"{total}s,", round(os.path.getsize(mp4) / 1e6, 2), "MB")

if __name__ == "__main__":
    main("--preview" in sys.argv)
