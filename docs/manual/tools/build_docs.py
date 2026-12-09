"""Writes the manual twice from content_a.py and content_b.py: ../README.md and ../latex/Chapters/Body.tex.

Block types: h, p, img, imgs, table, step, parts, screws, note, good, warn.
Inline markup in text: **bold**, `code`, [text](link).
"""
import os, re
import content_a, content_b

HERE = os.path.dirname(os.path.abspath(__file__))
CAT = content_a.CATALOG
BLOCKS = content_a.BLOCKS + content_b.BLOCKS
SCREW_COLOR = {6: "pink", 8: "blue", 12: "green", 16: "yellow", 20: "red"}
TITLE, AUTHOR = "Jansen Walker: assembly manual", "Juan Manuel Young Hoyos"
LINKS = [("This robot", content_a.REPO), ("Firmware", "https://github.com/Project-Olivaw/olivaw-fw"),
         ("App", "https://github.com/Project-Olivaw/olivaw-pilot"), ("Project Olivaw", "https://github.com/Project-Olivaw")]


def tex(s):
    """Inline markup to LaTeX."""
    out, pos = [], 0
    for m in re.finditer(r"\*\*(.+?)\*\*|`(.+?)`|\[(.+?)\]\((.+?)\)", s):
        out.append(esc(s[pos:m.start()]))
        if m.group(1):
            out.append(r"\textbf{%s}" % tex(m.group(1)))
        elif m.group(2):
            out.append(r"\code{%s}" % esc(m.group(2)).replace(r"\_", r"\_\allowbreak "))
        else:
            url = m.group(4)
            if url.startswith("../"):
                url = content_a.REPO + "/blob/master/" + url.replace("../", "")
            out.append(r"\href{%s}{%s}" % (url.replace("_", r"\_").replace("%", r"\%"), tex(m.group(3))))
        pos = m.end()
    out.append(esc(s[pos:]))
    return "".join(out)


def esc(s):
    for a, b in (("\\", r"\textbackslash "), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), (" x ", r"\,×\,")):
        s = s.replace(a, b)
    return s


def need_tex(qty, key):
    label, pic = CAT[key]
    if isinstance(pic, int):
        icon = r"\screwpic{%d}{Scr%d}" % (pic, pic)
    elif pic in ("washer", "insert", "pin"):
        icon = r"\%spic" % pic
    else:
        icon = r"\thumb{%s}" % pic
    return r"\need{%d}{%s}{%s}" % (qty, icon, esc(label))


def need_md(qty, key):
    label, pic = CAT[key]
    return "%d x %s%s" % (qty, label, " (%s)" % SCREW_COLOR[pic] if isinstance(pic, int) else "")


def table_tex(head, rows):
    short = max(len(r[0]) for r in rows) <= 32 and len(head) < 4
    spec = "@{}" + ("l" if short else "Y") + "Y" * (len(head) - 1) + "@{}"
    lines = [r"{\small\zebra\begin{tabularx}{\linewidth}{%s}" % spec, r"\toprule",
             " & ".join(r"\thd{%s}" % tex(h) for h in head) + r" \\ \midrule"]
    lines += [" & ".join(tex(c) for c in r) + r" \\" for r in rows]
    return "\n".join(lines + [r"\bottomrule", r"\end{tabularx}}", ""])


def table_md(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    return "\n".join(out + ["| " + " | ".join(r) + " |" for r in rows]) + "\n"


def emit(b):
    """One block -> (latex, markdown)."""
    k = b[0]
    if k == "h":
        return "\\section{%s}\n" % esc(b[1]), "## %s\n" % b[1]
    if k == "p":
        return tex(b[1]) + "\n", b[1] + "\n"
    if k == "img":
        return "\\begin{center}\\includegraphics[width=%.2f\\linewidth]{%s}\\end{center}\n" % (b[2], b[1]), \
               '<p align="center"><img src="img/%s.png" width="%d%%"></p>\n' % (b[1], int(b[2] * 100))
    if k == "imgs":
        n = b[2]
        w = 0.96 / n
        cells = ["\\begin{minipage}[b]{%.3f\\linewidth}\\centering\\includegraphics[width=\\linewidth,height=5.2cm,keepaspectratio]{%s}"
                 "\\par\\vspace{2pt}{\\small\\bfseries %s}\\end{minipage}" % (w, f, esc(c)) for f, c in b[1]]
        md = "| " + " | ".join('<img src="img/%s.png" width="%d">' % (f, 780 // n) for f, _ in b[1]) + " |\n|" + \
             " :---: |" * len(b[1]) + "\n| " + " | ".join("**%s**" % c for _, c in b[1]) + " |\n"
        return "\\begin{center}\n" + "\\hfill".join(cells) + "\n\\end{center}\n", md
    if k == "table":
        return table_tex(b[1], b[2]), table_md(b[1], b[2])
    if k == "step":
        _, sid, title, tag, parts, img, text, h = b
        needs = "\n".join(need_tex(q, key) for q, key in parts)
        t = "\\buildstep{%s}{%s}{%s}{%s}{%s}{%s}{%.1fcm}\n" % (sid, esc(title), tex(tag).replace("x ", "×\\,", 1) if tag.startswith("x ") else tex(tag), needs, img, tex(text), h)
        md = "### %s  %s%s\n\n" % (sid, title, "  (%s)" % tag if tag else "")
        if parts:
            md += "**You need:** " + ", ".join(need_md(q, key) for q, key in parts) + "\n\n"
        md += '<p align="center"><img src="img/%s.png" width="640"></p>\n\n%s\n' % (img, text)
        return t, md
    if k == "parts":
        cells = ["\\partcell{%d}{%s}{%s}" % (q, CAT[key][1], esc(CAT[key][0])) for q, key in b[1]]
        rows = ["".join(cells[i:i + 4]) for i in range(0, len(cells), 4)]
        t = "\\begin{center}\n" + "\\par\\vspace{4pt}\n".join(rows) + "\n\\end{center}\n"
        md = ""
        for i in range(0, len(b[1]), 4):
            row = b[1][i:i + 4]
            md += "| " + " | ".join('<img src="img/%s.png" width="150">' % CAT[key][1] for _, key in row) + " |\n"
            md += "|" + " :---: |" * len(row) + "\n| " + " | ".join("**%d x** %s" % (q, CAT[key][0]) for q, key in row) + " |\n\n"
        return t, md
    if k == "screws":
        t = "\\screwlegend\n"
        md = "Screws are colour-coded by length in the pictures (real ones are all the same colour):\n\n" + \
             table_md(["Screw", "Colour in the pictures"], [["M3 x %d" % n, c] for n, c in SCREW_COLOR.items()]) + \
             "\nYellow cylinders are heat-set inserts, light grey discs are washers.\n"
        return t, md
    env = {"note": "nota", "good": "goodbox", "warn": "aviso"}[k]
    mark = {"note": "> ", "good": "> ", "warn": "> **Warning.** "}[k]
    return "\\begin{%s}%s\\end{%s}\n" % (env, tex(b[1]), env), mark + b[1] + "\n"


def main():
    texs, mds = zip(*[emit(b) for b in BLOCKS])
    with open(os.path.join(HERE, "..", "latex", "Chapters", "Body.tex"), "w") as f:
        f.write("% Generated by tools/build_docs.py. Edit tools/content_*.py instead.\n" + "\n".join(texs))
    head = "# %s\n\n**%s** · [@Youngermaster](https://github.com/Youngermaster) · Project Olivaw\n\n" % (TITLE, AUTHOR)
    head += " · ".join("[%s](%s)" % l for l in LINKS) + "\n\n"
    head += "PDF version: [jansen-walker-assembly-manual.pdf](jansen-walker-assembly-manual.pdf)\n\n"
    head += '<p align="center"><img src="img/hero.png" width="640"></p>\n\n'
    head += "A four-leg walker with Jansen-linkage legs, two TT gearmotors and two printed chains. " \
            "109 printed pieces, 12 bearings, 52 screws.\n\n"
    foot = "\n## About this manual\n\nThe pictures are drawn from `hardware/cad/model/walker-assembly.step` by the scripts in " \
           "[`tools/`](tools/); the text lives in `tools/content_a.py` and `tools/content_b.py`. To rebuild everything " \
           "after a CAD change, run `./build.sh` in this folder.\n"
    with open(os.path.join(HERE, "..", "README.md"), "w") as f:
        f.write(head + "\n".join(mds) + foot)


if __name__ == "__main__":
    main()
