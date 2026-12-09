#!/usr/bin/env python3
"""
Build Psalm23 in 3 full-quality parts (~100MB each) for weak internet.
Uses 53 repo PNGs, subtle drift (no synthetic characters), CRF16 6000k.
Each part ~570s = 18 segments × ~32s → ~108MB silent → fits GitHub 100MB + Drive.
Run in sandbox (Arena) with imageio-ffmpeg, or Colab/Kaggle.
Usage:
  python scripts/build_parts.py --part 1   # build part1 only
  python scripts/build_parts.py --all      # build all 3 parts
  python scripts/build_parts.py --concat   # join parts via demuxer (fast, -c copy)
Sandbox: FFMPEG via imageio_ffmpeg (no apt needed)
"""
import argparse, pathlib, subprocess, json, textwrap, os, sys, shutil
try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
    FFPROBE = FFMPEG.replace("ffmpeg","ffprobe") if "ffmpeg" in FFMPEG else "ffprobe"
    cand = pathlib.Path(FFMPEG).parent / "ffprobe-linux-x86_64-v9.0.2"
    if cand.exists():
        FFPROBE = str(cand)
except:
    FFMPEG = "ffmpeg"
    FFPROBE = "ffprobe"
ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "build" / "psalm23-parts"
PICS = ROOT / "public/pics/psalm23-2025"
SCENES = {
  0: {"title": "FOREWORD — Why Psalm 23 Still Holds You", "dur": 120, "verse": "Foreword • Psalm 34:18"},
  1: {"title": "INTRO — SILENT PARCHMENT", "dur": 8, "verse": "Psalm 23 • Be still"},
  2: {"title": "HOOK — One Psalm, Your Whole Story", "dur": 55, "verse": "Psalm 23: Introduction"},
  3: {"title": "VERSE 1 — The Lord Is MY Shepherd • I Shall Not Want", "dur": 210, "verse": "The Lord is my shepherd — Psalm 23:1 • John 10:11"},
  4: {"title": "VERSE 2 — Green Pastures & Still Waters", "dur": 210, "verse": "He makes me lie down — Psalm 23:2 • Matthew 11:28"},
  5: {"title": "VERSE 3 — He Restores My Soul & Leads Me Right", "dur": 210, "verse": "He restores my soul — Psalm 23:3 • Joel 2:25"},
  6: {"title": "VERSE 4 — Fearless in the Darkest Valley", "dur": 270, "verse": "I will fear no evil — Psalm 23:4 • Isaiah 43:2"},
  7: {"title": "VERSE 5 — A Table Before You While Enemies Watch", "dur": 200, "verse": "You prepare a table — Psalm 23:5 • Romans 8:31"},
  8: {"title": "VERSE 6 — Goodness & Mercy Chasing You Home", "dur": 200, "verse": "Goodness & mercy shall follow — Psalm 23:6 • Lamentations 3:22"},
  9: {"title": "DWELL FOREVER — The House", "dur": 60, "verse": "I will dwell — Psalm 23:6 • John 14:2"},
  10: {"title": "CLOSING PRAYER & AFFIRMATIONS", "dur": 120, "verse": "Amen • 1 Peter 5:7"},
  11: {"title": "CHANNEL OUTRO — Subscribe & Share", "dur": 45, "verse": "Bible Stories at Abba's Table • Subscribe • Share"},
}
def build_sub_scenes():
    subs=[]
    for idx, sc in SCENES.items():
        dur=sc["dur"]
        n = max(1, round(dur/32))
        sub_dur = dur/n
        for i in range(n):
            subs.append({"scene_idx":idx,"sub_idx":i,"dur":sub_dur,"title":sc["title"],"verse":sc["verse"]})
    return subs
SUB_SCENES = build_sub_scenes()
 # fixed: 55 subs not 53
TOTAL = sum(s["dur"] for s in SUB_SCENES)
print(f"{len(SUB_SCENES)} subs total {TOTAL}s = {TOTAL/60:.1f}min")
PARTS = [
    {"id":1, "range":(0,18), "name":"part1-00-09min-1080p-CRF16.mp4"},
    {"id":2, "range":(18,36), "name":"part2-09-19min-1080p-CRF16.mp4"},
    {"id":3, "range":(36,55), "name":"part3-19-28min-1080p-CRF16.mp4"},
]
def ensure_dirs():
    (WORK/"overlays").mkdir(parents=True, exist_ok=True)
    (WORK/"segments").mkdir(parents=True, exist_ok=True)
    (WORK/"parts").mkdir(parents=True, exist_ok=True)
def make_overlays():
    from PIL import Image, ImageDraw, ImageFont
    W,H=1920,1080
    def font(sz,bold=False):
        for cand in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
            p=pathlib.Path(cand)
            if p.exists():
                try: return ImageFont.truetype(str(p), sz)
                except: pass
        return ImageFont.load_default()
    ftitle=font(58,True); fverse=font(28); fsmall=font(18)
    for i,sub in enumerate(SUB_SCENES):
        out=WORK/f"overlays/ov{i:02d}.png"
        if out.exists(): continue
        img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
        for y in range(H-320,H):
            d.rectangle([(0,y),(W,y+1)], fill=(0,0,0,int((y-(H-320))/320*130)))
        for j,line in enumerate(textwrap.wrap(sub["title"], width=30)):
            bbox=d.textbbox((0,0),line,font=ftitle); x=(W-(bbox[2]-bbox[0]))//2
            y=120+j*60
            d.text((x+2,y+2),line,font=ftitle,fill=(0,0,0,180)); d.text((x,y),line,font=ftitle,fill=(255,248,235),stroke_width=2,stroke_fill=(180,140,60))
        bbox=d.textbbox((0,0),sub["verse"],font=fverse); x=(W-(bbox[2]-bbox[0]))//2
        d.text((x+1,221),sub["verse"],font=fverse,fill=(0,0,0,120)); d.text((x,220),sub["verse"],font=fverse,fill=(255,247,220))
        label=f"BIBLE STORIES AT ABBA'S TABLE • {i+1}/{len(SUB_SCENES)} • PSALM 23"; bbox=d.textbbox((0,0),label,font=fsmall)
        d.text(((W-(bbox[2]-bbox[0]))//2,48),label,font=fsmall,fill=(255,255,255,200))
        img.save(out)
    print(f"overlays {len(SUB_SCENES)} ready")
def render_segments(start=0, end=55):
    repo_files=sorted(PICS.glob("ps23-*.png"))
    if not repo_files:
        raise RuntimeError(f"No pics at {PICS}")
    for i in range(start,end):
        sub=SUB_SCENES[i]
        dur=sub["dur"]
        src=repo_files[i % len(repo_files)]
        jpg=WORK/f"segments/scene{i:02d}.jpg"
        if not jpg.exists():
            subprocess.run([FFMPEG,"-y","-i",str(src),"-vf","scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1","-q:v","2",str(jpg)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        out=WORK/f"segments/seg{i:02d}.mp4"
        if out.exists() and out.stat().st_size>1_000_000:
            print(f"keep seg{i:02d} {out.stat().st_size/1e6:.1f}MB dur={dur:.1f}s")
            continue
        # NO OVERLAY - clean image only, CINEMATIC motion (fixed boring)
        # Alternating pan/zoom patterns to keep each scene distinct
        if i % 3 == 0:
            # slow zoom-in + right pan
            vf=f"scale=2360:1328:flags=lanczos,crop=1920:1080:x='(in_w-out_w)/2+sin(n*0.004+{i})*32':y='(in_h-out_h)/2+cos(n*0.003+{i})*18',eq=contrast=1.06:saturation=1.10:brightness=0.02,vignette=angle=PI/4:mode=forward"
        elif i % 3 == 1:
            # slow zoom-out + left pan (inverse)
            vf=f"scale=2320:1305:flags=lanczos,crop=1920:1080:x='(in_w-out_w)/2+cos(n*0.005+{i})*28':y='(in_h-out_h)/2+sin(n*0.004+{i})*22',eq=contrast=1.05:saturation=1.08:brightness=0.015"
        else:
            # gentle diagonal drift + warm lift
            vf=f"scale=2280:1283:flags=lanczos,crop=1920:1080:x='(in_w-out_w)/2+sin(n*0.007+{i})*26':y='(in_h-out_h)/2+sin(n*0.006+{i})*16',eq=contrast=1.06:saturation=1.12:brightness=0.02,vignette=angle=PI/3:mode=forward"
        cmd=[FFMPEG,"-y","-loop","1","-i",str(jpg),"-t",str(dur),"-vf",f"{vf},fps=30,format=yuv420p","-c:v","libx264","-crf","16","-preset","medium","-b:v","6000k","-maxrate","6000k","-bufsize","12000k","-pix_fmt","yuv420p","-r","30","-threads","1",str(out)]
        print(f"render seg{i:02d}/{end-1} dur={dur:.1f}s ...", flush=True)
        subprocess.run(cmd, check=True)
        print(f" -> {out.stat().st_size/1e6:.1f}MB")
def build_part(part_id):
    part=next(p for p in PARTS if p["id"]==part_id)
    s,e=part["range"]
    out=WORK/"parts"/part["name"]
    segs=[WORK/f"segments/seg{i:02d}.mp4" for i in range(s,e)]
    for p in segs:
        if not p.exists(): raise RuntimeError(f"missing {p}")
    lst=WORK/f"parts/concat-part{part_id}.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in segs))
    print(f"concat part{part_id}: {len(segs)} segs → {out.name}")
    subprocess.run([FFMPEG,"-y","-f","concat","-safe","0","-i",str(lst),"-c","copy",str(out)], check=True)
    print(f"part{part_id} ready {out.stat().st_size/1e6:.1f}MB {out}")
    return out
def concat_all():
    parts=[WORK/"parts"/p["name"] for p in PARTS]
    for p in parts:
        if not p.exists(): raise RuntimeError(f"missing part {p}")
    lst=WORK/"parts/concat-all.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    out=WORK/"Psalm23-25MIN-1080p-FULL-SILENT.mp4"
    subprocess.run([FFMPEG,"-y","-f","concat","-safe","0","-i",str(lst),"-c","copy",str(out)], check=True)
    print(f"FULL silent {out.stat().st_size/1e6:.0f}MB")
    return out
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--part", type=int, help="build single part 1|2|3")
    ap.add_argument("--all", action="store_true", help="build all 3 parts")
    ap.add_argument("--concat", action="store_true", help="join parts to full silent")
    args=ap.parse_args()
    ensure_dirs()
    # make_overlays()  # DISABLED: no overlay per user request
    if args.part:
        render_segments(*PARTS[args.part-1]["range"])
        build_part(args.part)
    elif args.all:
        for pid in [1,2,3]:
            render_segments(*PARTS[pid-1]["range"])
            build_part(pid)
        print("All parts built — ready for Drive upload (each ~90-110MB)")
    elif args.concat:
        concat_all()
    else:
        print("use --part 1  or --all  or --concat")
