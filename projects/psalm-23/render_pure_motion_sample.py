#!/usr/bin/env python3
"""
Pure-code motion graphics sample for Psalm 23 — midnight-blue, no static images, no shaking.
Renders 42s 1920x1080 30fps with word-pill highlights synced to voice.
Visual: midnight gradient + drifting orbs + vector metaphors (water waves, valley, cup, doorway)
"""
import pathlib, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FFMPEG = "/usr/local/lib/python3.11/dist-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"
W, H, FPS = 1920, 1080, 30
DURATION = 42  # seconds matches voice ~39.9 + padding
TOTAL_FRAMES = DURATION * FPS

# Words with timings (match voice_full.mp3 39.13s: 2s silence + 4 chapters)
def build_words(text, start, dur):
    toks = text.split()
    total_chars = sum(len(w) for w in toks)
    cur = start
    out=[]
    for w in toks:
        d = len(w)/total_chars * dur
        out.append((w, cur, cur+d))
        cur+=d
    return out

chapters = [
    ("Psalm 23 — Intro", "The Lord is My Shepherd", build_words("The Lord is my shepherd I shall not want He makes me lie down in green pastures He leads me beside still waters He restores my soul", 2.0, 10.15), "pasture"),
    ("Verse 4", "Even in the darkest valley", build_words("Even though I walk through the valley of the shadow of death I will fear no evil for You are with me Your rod and Your staff they comfort me", 12.3, 11.22), "valley"),
    ("Verse 5", "A table before my enemies", build_words("You prepare a table before me in the presence of my enemies You anoint my head with oil My cup overflows", 23.7, 8.1), "cup"),
    ("Verse 6", "Goodness and mercy follow me", build_words("Surely goodness and mercy shall follow me all the days of my life and I will dwell in the house of the Lord forever Amen", 31.9, 7.5), "doorway"),
]

# Fonts: try DejaVu Sans
try:
    font_bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    font_med = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    font_card = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
except:
    font_bold = ImageFont.load_default()
    font_med = font_bold
    font_small = font_bold
    font_card = font_bold

# Precompute gradient background base
def create_gradient():
    img = Image.new("RGB", (W,H))
    # vertical gradient midnight -> deep
    c1 = (10,20,40)  # #0a1428
    c2 = (30,58,107) # #1e3a6b
    c3 = (15,32,64)  # #0f2040
    c4 = (8,16,34)
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        if t < 0.33:
            tt = t/0.33
            r = int(c1[0]*(1-tt) + c2[0]*tt)
            g = int(c1[1]*(1-tt) + c2[1]*tt)
            b = int(c1[2]*(1-tt) + c2[2]*tt)
        elif t < 0.66:
            tt = (t-0.33)/0.33
            r = int(c2[0]*(1-tt) + c3[0]*tt)
            g = int(c2[1]*(1-tt) + c3[1]*tt)
            b = int(c2[2]*(1-tt) + c3[2]*tt)
        else:
            tt = (t-0.66)/0.34
            r = int(c3[0]*(1-tt) + c4[0]*tt)
            g = int(c3[1]*(1-tt) + c4[1]*tt)
            b = int(c3[2]*(1-tt) + c4[2]*tt)
        draw.line([(0,y),(W,y)], fill=(r,g,b))
    return img

base_gradient = create_gradient()

# Orbs definition
orbs = [
    {"x":0.12,"y":0.18,"r":380,"c":(126,200,227,25),"speed":0.18},
    {"x":0.78,"y":0.12,"r":420,"c":(90,140,200,30),"speed":0.22},
    {"x":0.85,"y":0.68,"r":360,"c":(140,180,220,22),"speed":0.16},
    {"x":0.15,"y":0.78,"r":400,"c":(70,110,170,28),"speed":0.20},
    {"x":0.50,"y":0.45,"r":520,"c":(100,150,210,15),"speed":0.12},
]

out_dir = pathlib.Path("out/psalm23-pure-motion")
out_dir.mkdir(parents=True, exist_ok=True)
tmp_frames = pathlib.Path("/tmp/psalm23_frames")
tmp_frames.mkdir(exist_ok=True)
# Clear old
for f in tmp_frames.glob("frame*.png"):
    f.unlink(missing_ok=True)

# Helper to draw rounded pill
def draw_pill(draw, x, y, w, h, fill, outline=None):
    r = h//2
    draw.rounded_rectangle([x,y,x+w,y+h], radius=r, fill=fill, outline=outline, width=2 if outline else 0)

# Precompute which chapter active per frame
def active_chap(t):
    for chap in chapters:
        label, ref, words, metaphor = chap
        start = words[0][1]
        end = words[-1][2]
        if start-0.4 <= t <= end+0.6:
            return chap
    return chapters[0]

for frame_idx in range(TOTAL_FRAMES):
    t = frame_idx / FPS
    chap = active_chap(t)
    label, ref, words, metaphor = chap

    # Create frame from gradient copy
    img = base_gradient.copy()
    overlay = Image.new("RGBA", (W,H), (0,0,0,0))
    draw = ImageDraw.Draw(overlay)

    # Drifting orbs (soft circles)
    for i, o in enumerate(orbs):
        dx = math.sin((frame_idx * o["speed"])/FPS + i)*22
        dy = math.cos((frame_idx * o["speed"]*0.7)/FPS + i*1.3)*16
        cx = int(W * o["x"] + dx)
        cy = int(H * o["y"] + dy)
        r = o["r"]
        # draw soft orb as translucent ellipse with blur approx via multiple layers
        for k in range(3):
            alpha = o["c"][3] // (k+1)
            rad = r - k*40
            draw.ellipse([cx-rad, cy-rad, cx+rad, cy+rad], fill=(o["c"][0], o["c"][1], o["c"][2], alpha), outline=None)

    # Vector metaphor - simple per type
    # We use faint white shapes at center with low opacity
    mx, my = W//2, H//2
    breath = 1 + math.sin(frame_idx*0.04)*0.015
    if metaphor == "pasture":
        # hills
        for k in range(2):
            yoff = 380 if k==0 else 420
            pts = [(0, yoff+20), (200, 280 if k==0 else 360), (420, 340 if k==0 else 400), (820, 300 if k==0 else 380), (1200, 360 if k==0 else 420), (1920, 360 if k==0 else 420), (1920, 1080), (0,1080)]
            # scale breath
            draw.polygon(pts, fill=(255,255,255, 12 if k==0 else 8))
        # flowing waves
        for i in range(3):
            y_wave = 320 + i*22
            # draw wavy line using segments
            points=[]
            offset = (frame_idx*0.6) % 80
            for x in range(-40, W+80, 20):
                wx = x + offset
                wy = y_wave + math.sin((x+frame_idx*1.2)/80)*8
                points.append((wx, wy))
            draw.line(points, fill=(126,200,227, 90 - i*20), width=2)
        # staff
        draw.line([(W-450, 160), (W-450, 420)], fill=(184,224,240,230), width=4)
        draw.arc([W-470, 120, W-430, 180], 0, 180, fill=(184,224,240,230), width=4)
        draw.ellipse([W-464, 406, W-436, 434], outline=(126,200,227,130), width=2)
    elif metaphor == "valley":
        draw.polygon([(0,120),(180,140),(200,1080),(0,1080)], fill=(15,30,60,240), outline=(126,200,227,45))
        draw.polygon([(1920,120),(1740,140),(1720,1080),(1920,1080)], fill=(15,30,60,240), outline=(126,200,227,45))
        # path
        path_pts=[]
        for x in range(200, 1920-200, 10):
            px = x
            py = 480 + math.sin(x/200)*8 - (frame_idx*0.1)%5
            path_pts.append((px, py))
        draw.line(path_pts, fill=(126,200,227,230), width=3)
        # light at end
        draw.ellipse([610-90, 220-55, 610+90, 220+55], fill=(255,255,255,35))
        draw.ellipse([610-4, 220-4, 610+4, 220+4], fill=(255,255,255,240))
    elif metaphor == "cup":
        # table
        draw.rounded_rectangle([W//2-220, 300, W//2+220, 314], radius=7, fill=(255,255,255,30))
        # cup
        draw.rounded_rectangle([W//2-80, 120, W//2+80, 270], radius=18, fill=(255,255,255,20), outline=(184,224,240,220), width=3)
        draw.ellipse([W//2-62, 175, W//2+62, 195], fill=(126,200,227,55))
        # overflow drip
        drip_x = W//2+80
        draw.line([(drip_x,140),(drip_x+15,160),(drip_x-5,190),(drip_x+12,210),(drip_x,240)], fill=(126,200,227,220), width=3, joint="curve")
        draw.ellipse([drip_x-6, 240-6, drip_x+6, 240+6], fill=(126,200,227,230))
    elif metaphor == "doorway":
        # doorway arch
        draw.rounded_rectangle([W//2-100, 80, W//2+100, 460], radius=80, fill=(255,255,255,18), outline=(184,224,240,240), width=4)
        # inner glow rect
        draw.rounded_rectangle([W//2-85, 100, W//2+85, 460], radius=70, fill=(255,255,255,16), outline=(255,255,255,45), width=1)
        # rays
        for i in range(5):
            x2 = W//2 -80 + i*40
            draw.line([(W//2,140),(x2,20)], fill=(255,255,255,40), width=1)
        draw.ellipse([W//2-110, 460-14, W//2+110, 460+14], fill=(126,200,227,45))

    # Composite overlay onto base with alpha
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw2 = ImageDraw.Draw(img)

    # Vignette (darken edges)
    # simple radial via semi-transparent rectangle at bottom
    # We'll draw a subtle top bar for progress
    progress = frame_idx / TOTAL_FRAMES
    draw2.rectangle([0,0, int(W*progress), 4], fill=(126,200,227))

    # Verse callout card at top center
    card_text = f"{label} • {ref}"
    # card bg
    card_w = 480
    card_h = 44
    card_x = W//2 - card_w//2
    card_y = 78
    # blur bg approximated with semi-transparent
    draw2.rounded_rectangle([card_x, card_y, card_x+card_w, card_y+card_h], radius=22, fill=(255,255,255,23), outline=(255,255,255,35), width=1)
    # badge
    badge = label
    # measure
    try:
        bbox = draw2.textbbox((0,0), badge, font=font_small)
        bw = bbox[2]-bbox[0]
    except:
        bw = len(badge)*9
    badge_x = card_x+12
    badge_y = card_y+12
    draw2.rounded_rectangle([badge_x, badge_y, badge_x+bw+22, badge_y+20], radius=11, fill=(126,200,227,55), outline=(126,200,227,90), width=1)
    draw2.text((badge_x+11, badge_y+2), badge, fill=(126,200,227), font=font_small, stroke_width=0)
    # ref text
    ref_x = badge_x+bw+34
    draw2.text((ref_x, card_y+13), ref, fill=(248,251,255), font=font_small)

    # Word pills - centered wrapping
    # Build lines: measure each pill width and wrap to max 1160
    max_line_w = 1160
    lines = []
    cur_line = []
    cur_w = 0
    for w, ws, we in words:
        # estimate pill width: text width + 28 padding
        try:
            bbox = draw2.textbbox((0,0), w, font=font_bold)
            tw = bbox[2]-bbox[0] + 28
        except:
            tw = len(w)*20 + 28
        if cur_w + tw + 10 > max_line_w and cur_line:
            lines.append(cur_line)
            cur_line=[]
            cur_w=0
        cur_line.append((w, ws, we, tw))
        cur_w += tw + 10
    if cur_line:
        lines.append(cur_line)

    # Now draw lines vertically centered
    total_h = len(lines)* (46+6)  # pill 38 + margin 6 + 6 gap
    start_y = H//2 - total_h//2 + 10
    for li, line in enumerate(lines):
        line_w = sum(tw for _,_,_,tw in line) + (len(line)-1)*10
        start_x = W//2 - line_w//2
        y = start_y + li*(46+6)
        x = start_x
        for w, ws, we, tw in line:
            active = ws <= t <= we
            past = t > we
            if active:
                # active: sky-blue pill, midnight text
                draw2.rounded_rectangle([x, y, x+tw, y+38], radius=19, fill=(126,200,227), outline=(255,255,255), width=2)
                draw2.text((x+14, y+6), w, fill=(10,20,40), font=font_bold)
            elif past:
                # past: deep midnight translucent, white text - high contrast
                draw2.rounded_rectangle([x, y, x+tw, y+38], radius=19, fill=(30,58,107), outline=(126,200,227), width=1)
                draw2.text((x+14, y+6), w, fill=(248,251,255), font=font_bold)
            else:
                # future: very dim
                draw2.rounded_rectangle([x, y, x+tw, y+38], radius=19, fill=(15,32,64), outline=(255,255,255), width=1)
                draw2.text((x+14, y+6), w, fill=(180,200,220), font=font_bold)
            x += tw + 10

    # Bottom subtitle hint
    draw2.text((W//2-180, H-110), "Psalm 23  •  Pure Motion Graphics  •  No Static Images", fill=(255,255,255,110), font=font_med, anchor="mm")
    # Branding pill
    brand = "Bible Stories at Abba's Table  •  Psalm 23 Motion"
    try:
        bbox = draw2.textbbox((0,0), brand, font=font_small)
        bw2 = bbox[2]-bbox[0] + 32
    except:
        bw2 = len(brand)*8+32
    bx = W//2 - bw2//2
    by = H-48
    draw2.rounded_rectangle([bx, by, bx+bw2, by+28], radius=14, fill=(255,255,255,18), outline=(255,255,255,30), width=1)
    draw2.ellipse([bx+10, by+10, bx+18, by+18], fill=(126,200,227))
    draw2.text((bx+24, by+6), brand, fill=(248,251,255,220), font=font_small)

    # Save frame
    out_path = tmp_frames / f"frame{frame_idx:05d}.png"
    img.save(out_path, compress_level=1)

    if frame_idx % 150 == 0:
        print(f"[{frame_idx}/{TOTAL_FRAMES}] {t:.1f}s {label}")

print(f"All {TOTAL_FRAMES} frames rendered to {tmp_frames}")
