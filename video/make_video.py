"""Build the subtitle-only walkthrough video (no audio) and subtitles.srt.
Run from the repo root:  python video/make_video.py
Needs: pip install pillow imageio-ffmpeg
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS, OUT = os.path.join(ROOT, "docs"), os.path.join(ROOT, "video")
FR = os.path.join(OUT, "frames")
NAVY, BLUE, MIST, WHITE, GREY = "#14304A", "#2B7BDB", "#E3E8EF", "#FFFFFF", "#5F6672"

def font(size, bold=False):
    for f in (("segoeuib.ttf" if bold else "segoeui.ttf"), "arialbd.ttf" if bold else "arial.ttf"):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default()

def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

# report screenshot: crop the Fabric chrome away
shot = os.path.join(DOCS, "report_raw.jpg")
if os.path.exists(shot):
    Image.open(shot).crop((212, 126, 1192, 670)).save(os.path.join(DOCS, "report_oct2026.png"))

# (title, caption, picture or None, seconds)
SCENES = [
 ("Eat Good · from raw orders to a sales report",
  "Eat Good is a cloud kitchen company with 75 kitchens in Mumbai, Bengaluru, Hyderabad and Chennai. Goal: one trusted sales report, built in Microsoft Fabric.", None, 9),
 ("The source data",
  "Two SQLite files hold six tables: cities, kitchens, channels, menu items, orders and order lines. The data is synthetic. Orders can arrive twice and late.", "eatgood_erd.png", 10),
 ("Rules first, then build",
  "Every table and column is in the data dictionary. Business rules are in the domain notes. Names and rules are fixed in CLAUDE.md, and every plan is reviewed before it is built. Everything lives in one workspace, fabriclab_rev.", "shots/workspace_items.png", 11),
 ("Bronze: land the files as they are",
  "The .db files are uploaded to lh_bronze under Files/source. Notebook nb_01_bronze copies each file to local disk, reads it and writes bronze_ tables. Small tables are replaced; orders and order lines load only newer rows.", "shots/bronze_files.png", 11),
 ("Silver: clean it",
  "nb_02_silver keeps the latest copy of every order, fixes city spellings to the four real cities, and sets junk lines aside in silver_rejects with the reason. Money moves from paise to rupees.", "shots/silver_rejects.png", 11),
 ("Gold: shape it for reporting",
  "nb_03_gold builds the dim_ tables and fact_sales. Food sales come from the order lines, never from the order's food_value column. Delivered orders only.", "shots/gold_fact_sales.png", 10),
 ("The semantic model",
  "sm_eatgood_sales holds the measures: Revenue, Delivered orders, Avg order value, Items per order, and each one against the same days of the previous month.", "shots/semantic_model.png", 9),
 ("The report: mockup to real",
  "rpt_eatgood_sales follows the mockup: four KPI cards with green or red arrows, a daily revenue chart with a 7-day average, and cities, channels and menu items sorted by revenue.", "report_oct2026.png", 11),
 ("One pipeline, one Spark session",
  "pl_daily runs nb_01_bronze, then nb_02_silver, then nb_03_gold, each only if the step before succeeded. High concurrency is on and all three share one session tag, so there is no HTTP 430.", "shots/pipeline_canvas.png", 10),
 ("The run",
  "All three steps succeeded in 4 min 55 s: bronze 1 min 45 s, silver 1 min 37 s, gold 1 min 21 s.", "shots/pipeline_run.png", 9),
 ("Checking against Finance",
  "Revenue matches Finance to the paisa: ₹178,157,138.38. Delivered orders differ by 169 (358,320 vs 358,151): orders whose every line is junk leave the model.", None, 11),
]

def make_frame(i, title, cap, pic):
    im = Image.new("RGB", (W, H), MIST)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 150), fill=NAVY)
    d.text((70, 38), title, font=font(62, True), fill=WHITE)
    d.text((W - 190, 60), f"{i + 1} / {len(SCENES)}", font=font(34), fill="#C9D6E6")
    top = 175 if pic else 190
    if pic:
        src = os.path.join(DOCS, pic)
        if not os.path.exists(src): src = os.path.join(ROOT, pic)
        p = Image.open(src).convert("RGB")
        r = min((W - 160) / p.width, 500 / p.height)
        p = p.resize((int(p.width * r), int(p.height * r)))
        d.rectangle(((W - p.width) // 2 - 8, top - 8, (W + p.width) // 2 + 8, top + p.height + 8), fill=WHITE)
        im.paste(p, ((W - p.width) // 2, top))
        cy = top + p.height + 40
    else:
        cy = 330
    # caption box
    f = font(38 if pic else 56)
    lines = wrap(d, cap, f, W - 260)
    lh = f.size + 14
    bh = len(lines) * lh + 60
    y0 = cy
    d.rounded_rectangle((100, y0, W - 100, y0 + bh), 24, fill=WHITE)
    d.rectangle((100, y0, 116, y0 + bh), fill=BLUE)
    for k, ln in enumerate(lines):
        d.text((150, y0 + 30 + k * lh), ln, font=f, fill=NAVY)
    d.text((70, H - 50), "github.com/RevathiS2025/eatgood-fabric-medallion", font=font(26), fill=GREY)
    return im

def srt_t(s):
    h, m, sec = int(s // 3600), int(s % 3600 // 60), s % 60
    return f"{h:02}:{m:02}:{int(sec):02},{int(round((sec % 1) * 1000)):03}"

os.makedirs(FR, exist_ok=True)
for f in os.listdir(FR): os.remove(os.path.join(FR, f))
t, srt, n = 0.0, [], 0
for i, (title, cap, pic, secs) in enumerate(SCENES):
    im = make_frame(i, title, cap, pic)
    for _ in range(secs * FPS):
        im.save(os.path.join(FR, f"f{n:05}.png")); n += 1
    srt.append(f"{i + 1}\n{srt_t(t)} --> {srt_t(t + secs)}\n{title}. {cap}\n")
    t += secs
open(os.path.join(OUT, "subtitles.srt"), "w", encoding="utf-8").write("\n".join(srt))
import make_music
wav = make_music.make(t)
mp4 = os.path.join(OUT, "eatgood_walkthrough_music.mp4")
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                os.path.join(FR, "f%05d.png"), "-i", wav, "-vf", "fps=10,format=yuv420p", "-c:v", "libx264", "-crf", "23",
                "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", mp4], check=True)
print("done", mp4, f"{t:.0f}s,", round(os.path.getsize(mp4) / 1e6, 2), "MB")
