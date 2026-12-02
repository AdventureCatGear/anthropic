#!/usr/bin/env python3
"""Builds booth/booth.html: a 1920x1080 page whose picture is a pure function of time.
render.cjs steps it frame by frame and encodes an MP4.

    python3 booth/make_booth.py && node booth/render.cjs
"""
import base64, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import build

TOP = build.TOP
def uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()

b = build.Builder()
b.header(47, "light")
page, (cw, ch), side = b.page([9, 20, 21])
Y = lambda cap, y: y - TOP + b.offsets[cap]           # capture pixel -> layout pixel (header at 0, content below)

def focus(cap, r):                                    # a card, in layout pixels
    return [r[0], Y(cap, r[1]), r[2], r[3]]

LOGO, TITLE, SHOT, MOVE = 2.6, 3.0, 4.4, 1.1          # seconds
segment = dict(
    label="AI & Tokenomics",
    headline="Know where every AI dollar goes",
    sub="Cost and token usage across every cloud, provider and model",
    shots=[
        dict(rect=None, text="One dashboard for all of your AI spend"),
        dict(rect=focus(9, [209, 207, 414, 471]), text="AI cost across Azure, Google Cloud and AWS"),
        dict(rect=focus(9, [843, 686, 623, 472]), text="Cost per million tokens, ranked by model"),
        dict(rect=focus(20, [209, 320, 1257, 471]), text="How tokens were bought: batch, standard, cached"),
        dict(rect=focus(21, [209, 688, 1257, 472]), text="Attribute spend down to the individual user"),
    ])
cfg = dict(images=b.images, page=page, side=side, cw=cw, ch=ch, segments=[segment],
           t=dict(logo=LOGO, title=TITLE, shot=SHOT, move=MOVE), logo=uri(os.path.join(HERE, "cloudhealth-logo.webp"), "image/webp"))
fonts = "".join(f"@font-face{{font-family:Metropolis;font-weight:{w};src:url({uri(os.path.join(HERE, '..', 'fonts', f'metropolis-latin-{w}-normal.woff2'), 'font/woff2')})}}"
                for w in (400, 500, 600))
html = open(os.path.join(HERE, "booth.template.html"), encoding="utf8").read().replace("/*FONTS*/", fonts).replace("__CFG__", json.dumps(cfg, separators=(",", ":")))
open(os.path.join(HERE, "booth.html"), "w", encoding="utf8").write(html)
n = len(segment["shots"])
print("booth.html written;", "duration", LOGO + TITLE + n * SHOT + LOGO, "s")
