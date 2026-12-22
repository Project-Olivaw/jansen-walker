"""Pictures of the round-two concepts with the manual's renderer (scene.py), as round one's
render.py, plus a back view, the same-scale comparison sheet and the hero picture.

    JW_OUT=<out dir> python render2.py <walker mesh dir> <img dir> views d e f
    JW_OUT=<out dir> python render2.py <walker mesh dir> <img dir> sheet d e f
    JW_OUT=<out dir> python render2.py <walker mesh dir> <img dir> hero d b
    JW_OUT=<out dir> python render2.py <walker mesh dir> <img dir> voice d e f   (x-ray of the voice)
    JW_OUT=<out dir> python render2.py <walker mesh dir> <img dir> quick d     (scratch previews)

Per concept: r2-<x>-front.png, -side, -top, -back and -stride (legs at the crank angle where they
come closest to the hull, three-quarter rear). The battery tray is drawn in black: the concepts
recommend printing it in black PETG with the keel.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import render  # noqa: E402  (round one's renderer: scene_parts, fixed_shot, fonts)
import scene  # noqa: E402

scene.COLORS.insert(0, ("battery_tray", "print_black"))
OUT = render.OUT
FRONT, REAR, BACK = (1, -1.2, 0.8), (-1, 1.15, 0.75), (-1, -1.1, 0.7)


def parts_at(walker, key, t):
    return render.scene_parts(walker, key, t)


def views(walker, key, img, quick=False):
    p0 = parts_at(walker, key, 0.0)
    pre = os.path.join(img, "r2-%s-" % key)
    scene.shot(p0, pre + "front.png", old="*", pale=False, view=FRONT)
    scene.shot(p0, pre + "side.png", old="*", pale=False, view=(0, -1, 0))
    if quick:
        return
    scene.shot(p0, pre + "top.png", old="*", pale=False, view=(0, 0, 1), up=(1, 0, 0))
    scene.shot(p0, pre + "back.png", old="*", pale=False, view=BACK)
    chk = json.load(open(os.path.join(OUT, "check_%s.json" % key)))
    s = chk["swept"]
    pt = parts_at(walker, key, float(s["crank_deg"]))
    label = [("closest: %.1f mm at crank %d deg" % (s["gap"], s["crank_deg"]), s["at"], (-260, -170))]
    scene.shot(pt, pre + "stride.png", old="*", pale=False, view=REAR, labels=label)


def voice(walker, key, img):
    """X-ray: the armour as a ghost, the optional voice parts in colour."""
    p0 = parts_at(walker, key, 0.0)
    mine = [n for n in p0 if n.startswith(key + "_")]
    shown = [n for n in mine if "_voice_" in n]
    ghost = [n for n in mine if n not in shown and not n.split("/")[0].endswith(("_keel", "_deck"))]
    rest = [n for n in p0 if n not in ghost and n not in shown]
    scene.shot(p0, os.path.join(img, "r2-%s-voice.png" % key), new=[(shown, (0, 0, 0))], old=rest, ghost=ghost,
               pale=True, view=(1, 1.2, 0.8))


def caption(chk):
    """The walker as built (without the optional voice), and the closest leg with everything in."""
    m, s = chk["mass"], chk["swept"]
    net, margin = m["added_g"] - m["removed_g"], m["margin_after"]
    if "voice" in chk:
        net, margin = chk["voice"]["no_voice"]["net_g"], chk["voice"]["no_voice"]["margin"]
    return "%+.0f g net   torque margin %.3f   closest leg %.1f mm" % (net, margin, s["gap"])


def sheet(walker, keys, img, name="round2-concepts.png", titles=None, scale=150.0):
    rows = []
    for view in (render.FRONT, (0, -1, 0)):
        tiles = []
        for k in keys:
            info = json.load(open(os.path.join(OUT, "concept_%s.json" % k)))
            chk = json.load(open(os.path.join(OUT, "check_%s.json" % k)))
            tile = render.fixed_shot(parts_at(walker, k, 0.0), size=(1100, 760), scale=scale,
                                     focal=(5, 0, 0), view=view)
            tiles.append((k, info, chk, tile))
        rows.append(tiles)
    w, h = rows[0][0][3].size
    top, foot = 120, 90
    canvas = Image.new("RGB", (w * len(keys), top + 2 * h + foot), "white")
    d = ImageDraw.Draw(canvas)
    big, small = ImageFont.truetype(render.SAIRA, 46), ImageFont.truetype(render.SANS, 30)
    for i, (k, info, chk, _) in enumerate(rows[0]):
        title = (titles or {}).get(k, "%s  %s" % (k.upper(), info["title"].upper()))
        d.rectangle([i * w + 40, 40, i * w + 52, 98], fill=(249, 91, 22))
        d.text((i * w + 70, 36), title, font=big, fill=render.INK)
        for r, tiles in enumerate(rows):
            canvas.paste(tiles[i][3], (i * w, top + r * h))
        d.text((i * w + 40, top + 2 * h + 24), caption(chk), font=small, fill=render.INK)
    canvas.convert("P", palette="ADAPTIVE", colors=160).save(os.path.join(img, name), optimize=True)


def hero(walker, keys, img):
    """The favourite next to round one's B, same camera and scale."""
    titles = {keys[0]: "ROUND 2: %s" % json.load(open(os.path.join(OUT, "concept_%s.json" % keys[0])))["title"].upper(),
              keys[1]: "ROUND 1: B CARAPACE"}
    sheet(walker, keys, img, name="round2-hero.png", titles=titles)


if __name__ == "__main__":
    walker_dir, img, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    keys = sys.argv[4:]
    os.makedirs(img, exist_ok=True)
    walker = render.pose.load_walker(walker_dir)
    if mode in ("views", "quick"):
        for k in keys:
            views(walker, k, img, quick=mode == "quick")
    elif mode == "sheet":
        sheet(walker, keys, img)
    elif mode == "voice":
        for k in keys:
            voice(walker, k, img)
    elif mode == "hero":
        hero(walker, keys, img)
