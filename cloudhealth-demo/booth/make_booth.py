#!/usr/bin/env python3
"""Builds booth/booth.html: a 1920x1080 page whose picture is a pure function of time.
render.cjs steps it frame by frame and encodes an MP4.

    python3 booth/make_booth.py && node booth/render.cjs

Screens, renamed text and health badges come from the walkthrough's build.py, so the
booth video always matches it. Rectangles are pixels in the original capture.
"""
import base64, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import build

TOP = build.TOP
def uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()

ai, data = build.scenario_ai(), build.scenario_data()
images = {**ai["images"], **data["images"]}
pages = {}
def page(name, scr):
    pages[name] = dict(content=scr["content"], side=scr["side"], cw=scr["cw"], ch=scr["ch"], patches=scr["patches"])
    return scr
page("ai", ai["screens"]["ai"])
connect = page("connect", data["screens"]["connect"])
page("auth", data["screens"]["auth"]); page("datasets", data["screens"]["datasets"])

AI_OFF = {9: 0, 20: 847, 21: 1637}                    # scroll offsets of the stitched dashboard captures
def R(r, cap=None):                                   # capture pixels -> world pixels (header at the top)
    return [r[0], r[1] - TOP + (AI_OFF[cap] if cap else 0), r[2], r[3]]

dlg = connect["overlays"]["choose"]
DLG = dict(src=dlg["src"], x=(1529 - dlg["w"]) // 2, y=150, w=dlg["w"], h=dlg["h"])

# seconds: logo, title card, each shot, and the camera move at the end of a shot
TIMING = dict(logo=3.0, title=3.6, shot=5.4, move=1.4)
segments = [
    dict(label="AI & Tokenomics", headline="Know where every AI dollar goes",
         sub="Cost and token usage across every cloud, provider and model",
         shots=[
             dict(page="ai", rect=None, text="One dashboard for all of your AI spend"),
             dict(page="ai", rect=R([209, 207, 414, 471], 9), text="AI cost across Azure, Google Cloud and AWS"),
             dict(page="ai", rect=R([209, 686, 625, 472], 9), text="Daily cost by model, across every provider"),
             dict(page="ai", rect=R([209, 320, 1257, 471], 20), text="How tokens were bought: batch, standard, cached"),
             dict(page="ai", rect=R([209, 688, 1257, 472], 21), text="Attribute spend down to the individual user"),
         ]),
    dict(label="Data Connect", headline="Bring in the spend your cloud bill misses",
         sub="Databricks, file uploads and AI providers, next to AWS, Azure and Google Cloud",
         shots=[
             dict(page="connect", rect=None, text="Every outside data source in one place"),
             dict(page="connect", rect=R([220, 286, 1250, 400]), text="Health and last collection for each connection"),
             dict(page="connect", rect=[DLG["x"], DLG["y"], DLG["w"], DLG["h"]], overlay=DLG, text="Connect AWS, Databricks, OpenAI, Anthropic and more"),
             dict(page="auth", rect=R([217, 221, 1295, 366]), text="Add an AI provider with just an API key"),
             dict(page="datasets", rect=R([220, 238, 1289, 430]), text="Then report on it like any other dataset"),
         ]),
]
cfg = dict(images=images, pages=pages, segments=segments, t=TIMING, logo=uri(os.path.join(HERE, "cloudhealth-logo.webp"), "image/webp"))
fonts = "".join(f"@font-face{{font-family:Metropolis;font-weight:{w};src:url({uri(os.path.join(HERE, '..', 'fonts', f'metropolis-latin-{w}-normal.woff2'), 'font/woff2')})}}"
                for w in (400, 500, 600))
html = open(os.path.join(HERE, "booth.template.html"), encoding="utf8").read().replace("/*FONTS*/", fonts).replace("__CFG__", json.dumps(cfg, separators=(",", ":")))
open(os.path.join(HERE, "booth.html"), "w", encoding="utf8").write(html)
T = TIMING
print("booth.html written;", sum(T["logo"] + T["title"] + len(s["shots"]) * T["shot"] for s in segments) + T["logo"], "s")
