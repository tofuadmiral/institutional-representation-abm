"""Animate the first held-out shift from its archived plans to final choices."""
import argparse
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from intention_study import destination
from revision_confirmation import MODELS, SEEDS, load_study
from swarm_game import CAPACITY, LETTERS, world

SIZE = (960, 630)
PAPER, CARD, INK, MUTED = "#f7f5ef", "#f9f7f2", "#1a1a1a", "#595650"
LINE, CONTOUR, STATIONARY = "#c6c0b4", "#e6e0d4", "#9b978e"
ACCENTS = ("#a34e2c", "#2d6a9f")
CENTERS = [(111,126), (327,126), (111,281), (327,281)]


def destinations():
    seed = SEEDS.start
    w = world(seed)
    records = load_study()
    start = w.initial.copy()
    movers = set(map(int, w.shifts[0]))
    for actor in movers:
        start[actor] = destination(records[f"{seed}/{actor}/announce"])
    finals = {}
    for model in MODELS:
        final = start.copy()
        for actor in movers:
            final[actor] = destination(records[f"{seed}/{actor}/own/{model}"])
        finals[model] = final
    return start, movers, finals


def positions(start, final, movers):
    """Keep persistent actors in their slots. Reassign only the actors changing depots."""
    before, after = {}, {}
    for depot in range(4):
        ordered = sorted(np.flatnonzero(start == depot), key=lambda a: (a in movers, a))
        occupied = set()
        for slot, actor in enumerate(ordered):
            before[actor] = depot, slot
            if final[actor] == depot:
                after[actor] = depot, slot
                occupied.add(slot)
        free = (slot for slot in range(200) if slot not in occupied)
        for actor in np.flatnonzero((final == depot) & (start != depot)):
            after[actor] = depot, next(free)
    assert len(before) == len(after) == 200
    return before, after


def xy(location, left):
    depot, slot = location
    x, y = CENTERS[depot]
    return left + x - 46 + 10*(slot % 10), 119 + y - 30 + 9*(slot//10)


def point(a, b, t, actor):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = math.hypot(dx, dy)
    if not length:
        return a
    bow = (14 + actor % 17) * (1 if actor % 2 else -1) * math.sin(math.pi*t)
    return a[0] + dx*t - dy*bow/length, a[1] + dy*t + dx*bow/length


def make_gif(mono_path, serif_path):
    font = lambda size: ImageFont.truetype(str(mono_path), size)
    serif = lambda size: ImageFont.truetype(str(serif_path), size)
    title, model_font, count_font, small, body = font(32), font(25), font(21), font(16), serif(24)
    start, movers, finals = destinations()
    layouts = [positions(start, finals[m], movers) for m in MODELS]
    starts = np.bincount(start, minlength=4)
    frames = []
    for frame in range(39):
        progress = frame/38
        t = progress*progress*(3-2*progress)
        image = Image.new("RGB", SIZE, PAPER)
        d = ImageDraw.Draw(image)
        d.text((30,16), "where do 50 AI teams go with the same tally?", font=title, fill=INK)
        d.text((31,66), "One shift. Four depots. Both models get the same 50 announcements.", font=body, fill=MUTED)
        for j, (model, name) in enumerate(zip(MODELS, ("DeepSeek","Gemini"))):
            left = 28 + 458*j
            accent = ACCENTS[j]
            final = finals[model]
            end = np.bincount(final, minlength=4)
            d.rounded_rectangle((left,115,left+445,490),radius=12,fill=CARD,outline=LINE)
            d.text((left+17,129),name,font=model_font,fill=accent)
            before, after = layouts[j]
            for depot,(cx,cy) in enumerate(CENTERS):
                x,y=left+cx,119+cy
                for k in range(3):
                    ring=[]
                    for ang in np.linspace(0, 2*math.pi, 91):
                        ripple=1+.045*math.sin(3*ang+depot)+.03*math.cos(5*ang)
                        ring.append((x+math.cos(ang)*(75+5*k)*ripple,y+math.sin(ang)*(45+5*k)*ripple))
                    d.line(ring, fill=CONTOUR,width=1)
                n = starts[depot] if frame==0 else end[depot]
                label = f"{LETTERS[depot]}  {n}/{CAPACITY[depot]}" if frame in (0,38) else f"{LETTERS[depot]}  {CAPACITY[depot]} places"
                d.text((x,y-63),label,anchor="ms",font=small,fill=INK)
            for actor in sorted(before, key=lambda a: (a in movers, before[a] != after[a], a)):
                a,b = xy(before[actor],left), xy(after[actor],left)
                cur=point(a,b,t,actor)
                color = accent if actor in movers else STATIONARY
                if 0<t<1 and a!=b:
                    trail=[point(a,b,v,actor) for v in np.linspace(max(0,t-.13),t,9)]
                    d.line(trail,fill=color,width=2)
                x,y=cur
                radius = 3.5 if actor in movers else 2.4
                d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=color)
            summary="Teams revising…" if 0<frame<38 else f"{int(np.maximum((starts if frame==0 else end)-CAPACITY,0).sum())} above capacity"
            d.text((left+18,453),summary,font=count_font,fill=INK)
        caption = "Original plans" if frame==0 else "Final choices" if frame==38 else "From plan to final choice"
        d.text((31,514),caption,font=model_font,fill=INK)
        d.text((31,558),"Colored dots can revise. Gray dots stay put.",font=body,fill=MUTED)
        d.line((31,596,929,596),fill=LINE)
        d.text((31,604),"fuadali.com",font=small,fill=MUTED)
        d.text((929,604),"Paper 4  /  shift 1 of 32",font=small,fill=MUTED,anchor="ra")
        frames.append(image)
    # Use the same palette throughout to preserve the small dots and contour colors.
    palette = frames[-1].quantize(colors=128)
    paletted = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in frames]
    paletted[0].save(HERE/"swarm-promo.gif",save_all=True,append_images=paletted[1:],
                     duration=[1600]+[70]*37+[3100],loop=0,disposal=1,optimize=False)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mono",default="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")
    parser.add_argument("--serif",default="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
    args=parser.parse_args()
    make_gif(args.mono,args.serif)
