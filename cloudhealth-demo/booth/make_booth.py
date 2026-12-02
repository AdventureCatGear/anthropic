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

# ---- dark-theme captures (Anomaly Detection, Virtual Tags): each is one flat page ----
import io
from PIL import Image
CX, CY = 8, 96                                         # crop away the browser window, in 2000-wide capture pixels
def flat(n, dimmed=False, pill=False, classic=False):
    im = Image.open(os.path.join(HERE, "captures", f"{n}.webp")).convert("RGB")
    k = im.width / 2000
    h2 = int(im.height / k) - 8 - CY
    px = lambda x, y: "rgb(%d,%d,%d)" % im.getpixel((int(x * k), int(y * k)))
    buf = io.BytesIO(); im.crop((int(CX * k), int(CY * k), int(1992 * k), int((CY + h2) * k))).save(buf, "WEBP", quality=93)
    images[f"flat_{n}"] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()
    ink = "rgba(255,255,255,.4)" if dimmed else "#e9ecef"
    # the signed-in user and organization become the demo persona
    patches = [dict(r=D([1740, 102, 215, 60]), bg=px(1735, 132), html=f'<b>Alex Morgan</b><span>NX Demo</span>', cls="who", color=ink)]
    if pill:
        patches.append(dict(r=D([278, 119, 334, 22]), bg=px(300, 121), text="Organization: NX Demo", color=ink, size=15))
    if classic:                                        # customer and organization at the foot of the menu
        for y in (1318, 1386):
            patches.append(dict(r=D([58, y, 236, 28]), bg=px(20, y + 14), text="NX Demo", color=ink, size=16))
    pages[f"d{n}"] = dict(flat=f"flat_{n}", ww=1984, h=h2, bg=px(1000, 700), patches=patches)
    return px
def D(r):                                              # capture pixels -> world pixels of a flat page
    return [r[0] - CX, r[1] - CY, r[2], r[3]]
px69 = flat(69, classic=True); px70 = flat(70, classic=True); flat(68, classic=True)
flat(71, pill=True); flat(72, pill=True); flat(80, dimmed=True, pill=True); flat(83, dimmed=True, pill=True)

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
    dict(label="Anomaly Detection", headline="Catch cost spikes before the invoice does",
         sub="Unusual spend flagged automatically, with the root cause one click away",
         shots=[
             dict(page="d68", rect=None, text="Unusual spend, flagged automatically"),
             dict(page="d68", rect=D([328, 440, 1640, 210]), text="Every anomaly and its cost impact"),
             dict(page="d68", rect=D([328, 728, 1640, 610]), text="Each one traced to an account and service"),
             dict(page="d69", rect=D([328, 656, 1622, 532]), text="See the spike against normal daily spend",
                  wipe=dict(r=D([424, 712, 1510, 312]), color=px69(700, 1130))),
             dict(page="d70", rect=D([328, 407, 1622, 645]), text="One click to the root cause",
                  wipe=dict(r=D([522, 460, 1372, 428]), color=px70(700, 1010))),
         ]),
    dict(label="Virtual Tags", headline="Tag the untaggable",
         sub="Consistent tagging and compliance across clouds and business units",
         shots=[
             dict(page="d71", rect=None, text="Tag spend without touching the resource"),
             dict(page="d71", rect=D([319, 340, 1658, 500]), text="One tag across AWS, Azure and Google Cloud"),
             dict(page="d72", rect=D([686, 270, 1280, 585]), text="Rules assign the value. No re-tagging"),
             dict(page="d72", rect=D([306, 546, 364, 444]), text="Different rules for each cloud and account"),
             dict(page="d80", rect=D([495, 296, 1012, 937]), text="Tag the untaggable, like Kubernetes workloads"),
             dict(page="d83", rect=D([495, 412, 1012, 705]), text="Roll spend up to owners and business units"),
         ]),
]
cfg = dict(images=images, pages=pages, segments=segments, t=TIMING, logo=uri(os.path.join(HERE, "cloudhealth-logo.webp"), "image/webp"))
fonts = "".join(f"@font-face{{font-family:Metropolis;font-weight:{w};src:url({uri(os.path.join(HERE, '..', 'fonts', f'metropolis-latin-{w}-normal.woff2'), 'font/woff2')})}}"
                for w in (400, 500, 600))
html = open(os.path.join(HERE, "booth.template.html"), encoding="utf8").read().replace("/*FONTS*/", fonts).replace("__CFG__", json.dumps(cfg, separators=(",", ":")))
open(os.path.join(HERE, "booth.html"), "w", encoding="utf8").write(html)
T = TIMING
print("booth.html written;", sum(T["logo"] + T["title"] + len(s["shots"]) * T["shot"] for s in segments) + T["logo"], "s")
