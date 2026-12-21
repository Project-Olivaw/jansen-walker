"""Pictures of the concepts with the manual's renderer (docs/manual/tools/scene.py): colours by
name prefix, brand spool colours, the same lights and outlines as the assembly manual.

    JW_OUT=<out dir> python render.py <walker mesh dir> <img dir> a b c

Per concept: <x>-front.png (three-quarter front), <x>-side.png, <x>-top.png and <x>-stride.png
(legs at the crank angle where they come closest to the new parts, three-quarter rear).
Then concepts.png: the three side by side, same view, same scale.
"""
import json
import os
import sys

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

import pose

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # our project.py before the manual's
import scene  # noqa: E402

OUT = os.environ["JW_OUT"]
SAIRA = os.path.join(pose.ROOT, "docs", "manual", "latex", "fonts", "SairaExpanded-ExtraBold.ttf")
SANS = os.path.join(pose.ROOT, "docs", "manual", "latex", "fonts", "SourceSansPro-Regular.otf")
INK = (31, 29, 26)
FRONT, REAR = (1, -1.2, 0.8), (-1, 1.15, 0.75)


def scene_parts(walker, key, t):
    parts = pose.posed(walker, t)
    gone = tuple(json.load(open(os.path.join(OUT, "concept_%s.json" % key))).get("replaces", {}))
    parts = {n: m for n, m in parts.items() if not (gone and n.startswith(gone))}
    parts.update(pose.load_walker(os.path.join(OUT, "mesh_" + key)))
    return parts


def views(walker, key, img):
    chk = json.load(open(os.path.join(OUT, "check_%s.json" % key)))
    p0 = scene_parts(walker, key, 0.0)
    scene.shot(p0, os.path.join(img, key + "-front.png"), old="*", pale=False, view=FRONT)
    scene.shot(p0, os.path.join(img, key + "-side.png"), old="*", pale=False, view=(0, -1, 0))
    scene.shot(p0, os.path.join(img, key + "-top.png"), old="*", pale=False, view=(0, 0, 1), up=(1, 0, 0))
    s = chk["swept"]
    pt = scene_parts(walker, key, float(s["crank_deg"]))
    label = [("closest: %.1f mm at crank %d deg" % (s["gap"], s["crank_deg"]), s["at"], (-260, -170))]
    scene.shot(pt, os.path.join(img, key + "-stride.png"), old="*", pale=False, view=REAR, labels=label)


def fixed_shot(parts, size=(1100, 860), scale=136.0, focal=(0, 0, 4), view=FRONT):
    """scene.shot's look with a fixed camera, so several models share one scale."""
    pl = pv.Plotter(off_screen=True, window_size=(size[0] * scene.SS, size[1] * scene.SS))
    pl.set_background("white")
    pl.enable_parallel_projection()
    for n, m in parts.items():
        scene._add(pl, m, scene.color_of(n), weight=scene.weight_of(n), light=scene.is_light(n))
    pl.remove_all_lights()
    pl.enable_ssao(radius=6.0, bias=0.6, kernel_size=64, blur=True)
    for pos, inten in (((1, -1.5, 2.2), 0.95), ((-1.5, -0.4, 0.8), 0.45), ((0.3, 1.5, 0.6), 0.3)):
        light = pv.Light(position=pos, focal_point=(0, 0, 0), intensity=inten, light_type="camera light")
        light.positional = False
        pl.add_light(light)
    f = np.array(focal, float)
    pl.camera.focal_point = f
    pl.camera.position = f + np.array(view, float) / np.linalg.norm(view) * 2000
    pl.camera.up = (0, 0, 1)
    pl.camera.parallel_scale = scale
    img = Image.fromarray(pl.screenshot(return_img=True))
    pl.close()
    return img.resize(size, Image.LANCZOS)


def sheet(walker, keys, img):
    tiles = []
    for k in keys:
        info = json.load(open(os.path.join(OUT, "concept_%s.json" % k)))
        chk = json.load(open(os.path.join(OUT, "check_%s.json" % k)))
        tile = fixed_shot(scene_parts(walker, k, 0.0))
        tiles.append((k, info, chk, tile))
    w, h = tiles[0][3].size
    top, foot = 120, 120
    canvas = Image.new("RGB", (w * len(tiles), h + top + foot), "white")
    d = ImageDraw.Draw(canvas)
    big, small = ImageFont.truetype(SAIRA, 46), ImageFont.truetype(SANS, 30)
    for i, (k, info, chk, tile) in enumerate(tiles):
        canvas.paste(tile, (i * w, top))
        d.rectangle([i * w + 40, 40, i * w + 52, 98], fill=(249, 91, 22))
        d.text((i * w + 70, 36), "%s  %s" % (k.upper(), info["title"].upper()), font=big, fill=INK)
        m, s = chk["mass"], chk["swept"]
        line = "+%.0f g   torque margin %.2f   closest leg gap %.1f mm" % (
            m["added_g"] - m["removed_g"], m["margin_after"], s["gap"])
        d.text((i * w + 40, top + h + 30), line, font=small, fill=INK)
    canvas.convert("P", palette=Image.ADAPTIVE, colors=128).save(os.path.join(img, "concepts.png"), optimize=True)


if __name__ == "__main__":
    walker_dir, img = sys.argv[1], sys.argv[2]
    keys = sys.argv[3:]
    os.makedirs(img, exist_ok=True)
    walker = pose.load_walker(walker_dir)
    for k in keys:
        views(walker, k, img)
    if len(keys) > 1:
        sheet(walker, keys, img)
