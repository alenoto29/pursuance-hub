#!/usr/bin/env python3
"""Build "EDL App - Launch Creative needs v2.pptx".

Layout tokens are lifted from the source deck (EDL - Launch needs.pdf):
720x405 pt slide, Nunito Sans, teal title bar, purple/pink section badges,
two white cards, footer. Missing store screenshots are left as loud pink
placeholders; the companion PHOTO-CHECKLIST.md says what to drop where.
"""

import os
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "EDL - Launch needs v2.pptx")

FONT = "Nunito Sans"
TEAL = RGBColor(0x10, 0xC4, 0xB2)
PURPLE = RGBColor(0x5A, 0x52, 0xFF)
PINK = RGBColor(0xFF, 0x6C, 0x94)
DARK = RGBColor(0x22, 0x24, 0x30)
BODY = RGBColor(0x29, 0x29, 0x29)
GREY = RGBColor(0x77, 0x77, 0x77)
LINE = RGBColor(0xE0, 0xE0, 0xE4)
HEADFILL = RGBColor(0xEE, 0xEE, 0xEE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PINKBG = RGBColor(0xFF, 0xF0, 0xF4)

prs = Presentation()
prs.slide_width = Pt(720)
prs.slide_height = Pt(405)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- primitives

def txbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    return tf


def para(tf, first=False, space_before=0, space_after=3, line=1.15):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    p.line_spacing = line
    return p


def run(p, text, size=11, bold=False, color=BODY, italic=False):
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return r


def rect(slide, x, y, w, h, fill=None, line=None, width=0.75, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Pt(x), Pt(y), Pt(w), Pt(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(width)
    s.shadow.inherit = False
    s.text_frame.word_wrap = True
    return s


def badge(slide, label, index):
    """Product / Brand pill, stacked top-right like the source deck."""
    color = PURPLE if label == "Product" else PINK
    y = 17.4 + index * 38.8
    s = rect(slide, 621.6, y, 73.8, 33.3, fill=color)
    tf = s.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run(p, label, size=12, color=WHITE)


def slide_base(title, subtitle=None, badges=(), footer=True, subtitle_color=TEAL):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 17.6, 13.1, 54.6, fill=TEAL)
    tf = txbox(s, 24.5, 17.4, 580, 60)
    p = para(tf, first=True, space_after=1)
    run(p, title, size=20, bold=True, color=DARK)
    if subtitle:
        p2 = para(tf, space_after=0)
        run(p2, subtitle, size=11.5, bold=True, color=subtitle_color)
    for i, b in enumerate(badges):
        badge(s, b, i)
    if footer:
        ftf = txbox(s, 559.4, 386, 131.5, 14)
        fp = para(ftf, first=True)
        fp.alignment = PP_ALIGN.RIGHT
        run(fp, "papernest © 2026", size=7.5, color=DARK)
    return s


def card(slide, x, y, w, h, heading=None, heading_size=13):
    rect(slide, x, y, w, h, fill=WHITE, line=LINE)
    tf = txbox(slide, x + 14, y + 14, w - 28, h - 28)
    if heading:
        p = para(tf, first=True, space_after=8)
        run(p, heading, size=heading_size, bold=True, color=DARK)
        return tf, False
    return tf, True


def bullets(tf, items, size=10.5, first=False, indent_size=None, space_after=4):
    """items: str | (str, bold) | ("--", sub-bullet text)."""
    is_first = first
    for it in items:
        if isinstance(it, tuple):
            kind, text = it
        else:
            kind, text = "b", it
        p = para(tf, first=is_first, space_after=space_after)
        is_first = False
        if kind == "b":
            run(p, "●  ", size=size, color=PURPLE)
            _rich(p, text, size)
        elif kind == "sub":
            p.level = 1
            run(p, "     ○  ", size=size - 0.5, color=PURPLE)
            _rich(p, text, size - 0.5)
        elif kind == "plain":
            _rich(p, text, size)
        elif kind == "note":
            _rich(p, text, size - 1.5, color=GREY, italic=True)
    return tf


def _rich(p, text, size, color=BODY, italic=False):
    """**bold** segments inside a string."""
    for i, chunk in enumerate(text.split("**")):
        if chunk:
            run(p, chunk, size=size, bold=(i % 2 == 1), color=color, italic=italic)


def table(slide, x, y, w, cols, rows, col_w, header=True, size=9.5,
          row_h=22, head_h=24, zebra_until=None):
    """Lightweight table: filled header row, hairline separators."""
    cy = y
    if header:
        cx = x
        rect(slide, x, cy, w, head_h, fill=HEADFILL)
        for i, c in enumerate(cols):
            tf = txbox(slide, cx + 6, cy + 6, col_w[i] - 12, head_h - 8)
            p = para(tf, first=True)
            run(p, c, size=size, bold=True, color=DARK)
            cx += col_w[i]
        cy += head_h
    for ri, row in enumerate(rows):
        if zebra_until is not None and ri < zebra_until:
            rect(slide, x, cy, w, row_h, fill=RGBColor(0xF7, 0xF7, 0xFA))
        cx = x
        for i, cell in enumerate(row):
            tf = txbox(slide, cx + 6, cy + 5, col_w[i] - 12, row_h - 6)
            p = para(tf, first=True)
            _rich(p, cell, size)
            cx += col_w[i]
        rect(slide, x, cy + row_h, w, 0.75, fill=LINE)
        cy += row_h
    return cy


def placeholder(slide, x, y, w, h, label, url=None):
    s = rect(slide, x, y, w, h, fill=PINKBG, line=PINK, width=1.5)
    s.line.dash_style = 4  # msoLineDash
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(8)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run(p, "⬜  " + label, size=9.5, bold=True, color=RGBColor(0xC2, 0x2E, 0x5C))
    if url:
        p2 = para(tf, space_before=3)
        p2.alignment = PP_ALIGN.CENTER
        run(p2, url, size=7.5, color=RGBColor(0xC2, 0x2E, 0x5C))
    return s


def callout(slide, x, y, w, h, text, color=PURPLE):
    tf = txbox(slide, x, y, w, h)
    p = para(tf, first=True)
    _rich(p, text, 11, color=color)
    return tf


# ------------------------------------------------------------------- content

# 1 - cover
s = prs.slides.add_slide(BLANK)
tf = txbox(s, 60, 90, 600, 120)
p = para(tf, first=True, space_after=6)
p.alignment = PP_ALIGN.CENTER
run(p, "EDL App Launch", size=40, bold=True, color=DARK)
p = para(tf, space_after=0)
p.alignment = PP_ALIGN.CENTER
run(p, "Creative needs", size=40, bold=True, color=DARK)
tf2 = txbox(s, 60, 232, 600, 30)
p = para(tf2, first=True)
p.alignment = PP_ALIGN.CENTER
run(p, "06/08/2026", size=20, bold=True, color=TEAL)
tf3 = txbox(s, 60, 268, 600, 24)
p = para(tf3, first=True)
p.alignment = PP_ALIGN.CENTER
run(p, "Growth · France · for Brand & Product", size=12, color=GREY)

# 2 - asset shopping list
s = slide_base("What we are asking for",
               "One page for Brand and Product: every asset, its owner and its priority.",
               ("Product", "Brand"))
cols = ["Asset", "Qty", "Where it is used", "Owner", "Priority"]
cw = [160, 44, 198, 84, 82]
rows = [
    ["Store screenshots iOS", "5", "App Store default listing", "Brand", "**P0**"],
    ["Store screenshots Android", "5", "Google Play default listing", "Brand", "**P0**"],
    ["Google Play feature graphic", "1", "Play listing header", "Brand", "**P0**"],
    ["App preview video (iOS)", "1", "App Store + Apple Ads", "Brand", "**P1**"],
    ["GAC images", "12", "Google App Campaigns", "Brand", "**P1**"],
    ["GAC videos", "4", "Google App Campaigns + Shorts", "Brand", "**P1**"],
    ["Meta statics / videos", "6 / 3", "Meta Ads (once connected)", "Brand", "**P2**"],
    ["Launch-ready feature list", "1", "Input to every visual above", "Product", "**P0**"],
]
table(s, 24.5, 108, 568, cols, rows, cw, row_h=21)
callout(s, 24.5, 350, 600, 40,
        "→  P0 = blocks the launch listing. P1 = needed for first paid euro. "
        "P2 = Meta is not connected yet, but the brief starts now so creatives are not the bottleneck.")

# 3 - how the stores work
s = slide_base("How the stores work",
               "Same assets, two different jobs — this drives how we write the visuals.",
               ("Product", "Brand"))
tf, _ = card(s, 35.6, 100, 307.5, 200, "Apple App Store — precision")
bullets(tf, [
    "Ranks on **explicit metadata fields** (Title, Subtitle, Keywords)",
    "**Screenshot text is OCR-indexed** → the words on our visuals feed search relevance",
    "Custom Product Pages (**CPP**) allow intent-based variants",
    ("note", "Consequence: screenshot copy is not only conversion, it is ranking. No decorative wording."),
])
tf, _ = card(s, 376.9, 100, 307.5, 200, "Google Play — coverage")
bullets(tf, [
    "Ranks on **semantic analysis of the whole listing** (title, descriptions, reviews)",
    "**Screenshot text is not indexed**, but drives conversion hard",
    "Custom Store Listings (**CSL**) allow audience-based variants",
    ("note", "Consequence: on Play the visuals are pure CVR. Keywords belong in the description."),
])
callout(s, 35.6, 315, 640, 60,
        "→  **Apple rewards precision, Google rewards semantic coverage — both reward good experiences.** "
        "We design one asset system and adapt the copy per store, never the opposite.")

# 4 - ASO production / what
s = slide_base("ASO — App Store and Google Play",
               "A store screenshot sequence that explains état des lieux in a few seconds.",
               ("Product", "Brand"))
tf, _ = card(s, 35.6, 100, 307.5, 244, "Launch production")
bullets(tf, [
    "**5 screenshots for iOS**",
    "**5 screenshots for Android**",
    "**1 Google Play feature graphic**",
    "**1 app preview video**",
])
p = para(tf, space_before=6, space_after=4)
_rich(p, "**First 3 screenshots** = the conversion sequence. Everything else is secondary.", 10.5)
p = para(tf, space_before=4)
_rich(p, "One asset per message: 5 messages, 5 screenshots. No filler visuals.", 10)
p = para(tf, space_before=8)
_rich(p, "Separate Android and iOS exports even when the concept is shared (dimensions differ).", 9)
tf, _ = card(s, 376.9, 100, 307.5, 244, "What?")
bullets(tf, [
    "1st one: **main value proposition**",
    "**One message per screenshot**",
    "**Launch-ready features only**",
    "AI pre-fill of the inventory",
    "Room-by-room, item-by-item structure",
    "Complete PDF report",
    "In-app signature by both parties",
    "Archiving and retrieval",
])

# 5 - ASO reuse / cadence
s = slide_base("ASO — App Store and Google Play",
               "A store screenshot sequence that explains état des lieux in a few seconds.",
               ("Product", "Brand"))
tf, _ = card(s, 35.6, 100, 307.5, 220, "Reuse")
p = para(tf, first=False, space_after=8)
_rich(p, "These assets also support:", 10.5)
bullets(tf, ["Apple Ads (and its Custom Product Pages)",
             "Google App Campaigns",
             "Meta Ads",
             "CPP / CSL variants by role (phase 2)"])
tf, _ = card(s, 376.9, 100, 307.5, 220, "Production type & cadence")
p = para(tf, space_after=8)
_rich(p, "One-off at launch, then occasional iteration:", 10.5)
bullets(tf, ["after the first conversion data",
             "every 2–4 months",
             "after a major product release",
             "when testing a new positioning angle"])
callout(s, 35.6, 335, 640, 40,
        "→  Do not rebuild the set to iterate. Replace the weakest screenshot, keep the rest stable.")

# 6 - ASO specs
s = slide_base("ASO — App Store and Google Play",
               "Technical specifications.", ("Product", "Brand"))
tf = txbox(s, 35.6, 100, 300, 250)
p = para(tf, first=True, space_after=6)
run(p, "Apple App Store screenshots", size=11.5, bold=True, color=DARK)
bullets(tf, ["1–10 screenshots per device (iPhone + iPad)",
             "JPG, JPEG or PNG — no transparency",
             "**up to 10 MB** per image",
             "iPhone: **1290 × 2796 px**",
             "iPad: **2064 × 2752 px** (portrait)"], size=10)
p = para(tf, space_before=10, space_after=6)
run(p, "Apple App Preview", size=11.5, bold=True, color=DARK)
bullets(tf, ["**1 preview video, max 30 seconds**",
             "mostly footage captured inside the app",
             "**must work without sound**",
             "reused in Apple Ads"], size=10)
tf = txbox(s, 376.9, 100, 300, 250)
p = para(tf, first=True, space_after=6)
run(p, "Google Play screenshots", size=11.5, bold=True, color=DARK)
bullets(tf, ["JPG or PNG — **up to 8 MB** per image",
             "phone: **1080 × 1920 px**",
             "**minimum 4 screenshots** to be eligible for promotion"], size=10)
p = para(tf, space_before=10, space_after=6)
run(p, "Google Play feature graphic", size=11.5, bold=True, color=DARK)
bullets(tf, ["**1024 × 500 px**, JPG or 24-bit PNG",
             "no transparency",
             "keep critical content **centered** (it can be cropped)"], size=10)
p = para(tf, space_before=10, space_after=6)
run(p, "Google Play promo video", size=11.5, bold=True, color=DARK)
bullets(tf, ["YouTube link — later, low priority"], size=10)
callout(s, 35.6, 352, 640, 40,
        "→  **Good to know:** Apple Ads runs on the existing App Store assets and CPPs. "
        "Expect to iterate Apple Store assets more often than Play ones.")

# 7 - current EDL assets
s = slide_base("ASO — App Store and Google Play",
               "Where we stand today.", ("Product", "Brand"))
tf = txbox(s, 35.6, 96, 300, 20)
p = para(tf, first=True)
run(p, "Current Google Play feature graphic:", size=12, bold=True, color=DARK)
tf = txbox(s, 376.9, 96, 300, 20)
p = para(tf, first=True)
run(p, "Current Google Play screenshots:", size=12, bold=True, color=DARK)
fg = os.path.join(IMG, "slide5_0.png")
sc = os.path.join(IMG, "slide5_1.png")
if os.path.exists(fg):
    s.shapes.add_picture(fg, Pt(35.6), Pt(124), width=Pt(300))
if os.path.exists(sc):
    s.shapes.add_picture(sc, Pt(376.9), Pt(124), width=Pt(300))
callout(s, 35.6, 290, 640, 80,
        "→  **Gaps to close:** only 3–5 visuals, no iOS equivalent of the Play set, "
        "slot 1 spends the most valuable screenshot on a generic claim "
        "(“nouvelle génération”) instead of the “Aha!” moment, and nothing is "
        "modular enough to be reused in CPP / CSL or paid.")

# 8 - checklist / why
s = slide_base("ASO — App Store and Google Play",
               "Assets optimization checklist.", ("Product", "Brand"))
tf = txbox(s, 35.6, 96, 380, 280)
p = para(tf, first=True, space_after=8)
run(p, "Assets Optimization Checklist", size=12.5, bold=True, color=DARK)
for line in [
    "✅  **Show the “Aha!” moment first:** screenshot 1 must say why to install "
    "(the AI fills the état des lieux for you).",
    "✅  **One benefit per screenshot:** a single idea, readable in under 2 seconds.",
    "✅  **Benefit, not feature:** “Signature” → “Signed by both parties, no dispute later”.",
    "✅  **User language:** état des lieux, entrée / sortie, dépôt de garantie, "
    "logement, locataire — not internal product words.",
    "✅  **Design modular sets:** visuals that can be reordered for CPP, CSL and paid.",
    "✅  **Launch-ready features only:** nothing that users cannot use today.",
]:
    p = para(tf, space_after=7)
    _rich(p, line, 10)
tf = txbox(s, 440, 96, 245, 280)
p = para(tf, first=True, space_after=10)
p.alignment = PP_ALIGN.CENTER
run(p, "Why?", size=12.5, bold=True, color=DARK)
for step in ["Search intent", "↓", "Dedicated store page (CPP / CSL)", "↓",
             "Relevant screenshots", "↓", "Higher conversion"]:
    p = para(tf, space_after=3)
    p.alignment = PP_ALIGN.CENTER
    run(p, step, size=10.5, bold=(step != "↓"), color=PURPLE)
p = para(tf, space_before=10, space_after=4)
_rich(p, "Better **alignment** between the acquisition message and the store experience.", 9.5)
p = para(tf, space_after=4)
_rich(p, "Higher install conversion through **intent-based personalization**.", 9.5)

# 9 - screenshot sequence
s = slide_base("ASO — App Store and Google Play",
               "Recommended screenshot sequence (default store listing).", ("Product", "Brand"))
cols = ["#", "Goal", "Main message (FR — store copy)"]
cw = [30, 175, 400]
rows = [
    ["1", "**Hook: AI does the work**", "Boosté par l’IA : dictez, l’app pré-remplit votre état des lieux"],
    ["2", "**Structure**", "Pièce par pièce, élément par élément : rien n’est oublié"],
    ["3", "**Proof**", "Un rapport complet, clair et partageable en un instant"],
    ["4", "**Trust**", "Signature simple et rapide, directement dans l’app"],
    ["5", "**Peace of mind**", "Vos états des lieux archivés et retrouvables à tout moment"],
]
table(s, 24.5, 104, 605, cols, rows, cw, row_h=27, zebra_until=3)
callout(s, 24.5, 262, 610, 60,
        "→  Same five messages as the current Play set, **reordered**: the “Aha!” "
        "(AI pre-fill) moves to slot 1 and the generic “nouvelle génération” claim is dropped. "
        "Rows 1–3 are the conversion sequence.")
tf = txbox(s, 24.5, 330, 610, 50)
p = para(tf, first=True)
_rich(p, "FR wording above is re-read from the current Play visuals — to be validated with Brand "
         "before production. Additional sequences (CPP / CSL) come after this default listing is validated.",
      9, color=GREY, italic=True)

# 10 - CPP / CSL phase 2
s = slide_base("ASO — CPP / CSL",
               "Phase 2: one store page per audience, after the default listing is validated.",
               ("Product", "Brand"))
cols = ["Variant", "Audience", "Angle", "Hook screenshot"]
cw = [110, 130, 190, 175]
rows = [
    ["**Landlord**", "Private owner, 1–3 lots", "Do a professional état des lieux without an agency",
     "AI pre-fill"],
    ["**Agency / pro**", "Agencies, property managers", "Volume, speed, compliant and archived reports",
     "Room-by-room structure"],
    ["**B2C / tenant**", "Tenant entering or leaving", "Protect the dépôt de garantie",
     "Signature + archive"],
]
table(s, 24.5, 108, 605, cols, rows, cw, row_h=34)
callout(s, 24.5, 250, 610, 80,
        "→  Landlord is the **default listing** audience. The other two get a CPP (iOS) / CSL (Android) "
        "built from the same modular components — no new shoot, only reordering and copy swaps.")
tf = txbox(s, 24.5, 330, 610, 50)
p = para(tf, first=True)
_rich(p, "Which role monetizes best is not established yet — no revenue claim per role in this deck. "
         "The split above is an acquisition hypothesis to test, not a segmentation we have proven.",
      9, color=GREY, italic=True)

# 11-13 - benchmark
BENCH = [
    ("Competitive benchmark — Google Play", [
        ("nockee — État des lieux", "Google Play",
         "play.google.com → search “nockee état des lieux”",
         ["Direct competitor on the same keyword", "Consumer-facing naming"]),
        ("ImmoPad", "Google Play",
         "play.google.com/store/apps/details?id=com.immopad.immopad_hd",
         ["Established pro / B2B EDL software", "Listing reads as a tool, not a benefit"]),
    ]),
    ("Competitive benchmark — App Store", [
        ("Startloc", "App Store",
         "apps.apple.com/es/app/startloc/id6484595079",
         ["Listed on the ES store — check the FR listing", "Positioning to confirm after capture"]),
        ("ZIIIMO États des lieux 4", "App Store",
         "apps.apple.com → search “ZIIIMO états des lieux”",
         ["Publisher: 9h41 Inc.", "Version-numbered name → long-lived product"]),
    ]),
]
for title, apps in BENCH:
    s = slide_base(title, "Direct competitors on “état des lieux”.", ("Product", "Brand"))
    for i, (name, store, url, notes) in enumerate(apps):
        x = 35.6 + i * 341.3
        tf = txbox(s, x, 92, 307.5, 34)
        p = para(tf, first=True)
        run(p, name, size=12.5, bold=True, color=PURPLE)
        p2 = para(tf)
        run(p2, store, size=9, color=GREY)
        placeholder(s, x, 126, 307.5, 150,
                    "SCREENSHOT — full store listing + screenshot strip", url)
        tf = txbox(s, x, 284, 307.5, 90)
        bullets(tf, notes + [("note", "Angle / target / weakness: to complete after capture.")],
                size=9.5, first=True)

s = slide_base("Competitive benchmark — EDOUARD immo",
               "The closest positioning to ours: AI-assisted, price-led.", ("Product", "Brand"))
placeholder(s, 35.6, 100, 307.5, 190,
            "SCREENSHOT — edouard.immo homepage + its App Store / Play listing",
            "edouard.immo")
tf, _ = card(s, 376.9, 100, 307.5, 190, "What they claim")
bullets(tf, [
    "“Logiciel et application d’état des lieux **assisté par l’intelligence artificielle**”",
    "“États des lieux **professionnels rapidement**”",
    "**Dès 2,90 €**",
    ("note", "Taken verbatim from their own site — the only competitor claim verified so far."),
], size=10)
callout(s, 35.6, 305, 640, 70,
        "→  They own both **AI** and **price** in their copy. Our credit pricing "
        "(4,99 € for one, 19,99 € for five) sits above their entry price, so the visuals "
        "should compete on **the report and the signature**, not on the euro.")

# 14 - white space
s = slide_base("Benchmark — where the white space is",
               "Hypotheses to validate once the captures are in.", ("Product", "Brand"))
cols = ["What the market does", "What we can own", "Where it shows up"]
cw = [200, 210, 195]
rows = [
    ["Interface screenshots, feature lists", "Benefit-first sequence, one idea per visual",
     "Screenshots 1–3"],
    ["Pro / B2B tone (ImmoPad, Startloc)", "A landlord doing it alone, without an agency",
     "Default listing"],
    ["AI as a headline feature (EDOUARD)", "AI as a **result**: the report writes itself",
     "Hook screenshot"],
    ["Silent on the end of the tenancy", "Dépôt de garantie protected by a signed report",
     "Screenshots 4–5, CPP tenant"],
]
table(s, 24.5, 108, 605, cols, rows, cw, row_h=36)
tf = txbox(s, 24.5, 300, 610, 60)
p = para(tf, first=True)
_rich(p, "Rows 1–2 describe listings we have not captured yet: treat them as expectations to confirm, "
         "not as findings. Fill this table in during the capture pass — see PHOTO-CHECKLIST.md.",
      9, color=GREY, italic=True)

# 15-16 - adjacent-sector inspiration
INSP = [
    ("Inspirations — adjacent sector (proptech FR)", [
        ("SeLoger", "Real-estate marketplace — dense info made readable"),
        ("Bien’ici", "Map-first listing, strong visual hierarchy"),
    ]),
    ("Inspirations — adjacent sector (proptech FR)", [
        ("PAP — Particulier à Particulier", "Speaks to owners without an agency: our exact tone target"),
        ("Garantme / Flatlooker", "Rental admin made reassuring — trust cues, signature, documents"),
    ]),
]
for title, apps in INSP:
    s = slide_base(title, "Craft reference only — not competitors.", ("Brand",))
    for i, (name, why) in enumerate(apps):
        x = 35.6 + i * 341.3
        tf = txbox(s, x, 92, 307.5, 34)
        p = para(tf, first=True)
        run(p, name, size=12.5, bold=True, color=PURPLE)
        p2 = para(tf)
        run(p2, why, size=9, color=GREY)
        placeholder(s, x, 132, 307.5, 150,
                    "SCREENSHOT — store listing (screenshot strip)",
                    "search the app on the store")
    callout(s, 35.6, 300, 640, 60,
            "→  Use these for **craft level** (typography, hierarchy, how much text fits a screenshot). "
            "Do not copy their message — they sell a different product.")

# 17 - Apple Ads
s = slide_base("Apple Ads",
               "No dedicated production: Apple Ads runs on the store assets.", ("Product", "Brand"))
tf, _ = card(s, 35.6, 100, 307.5, 230, "Launch production")
bullets(tf, [
    "**0 new assets** at launch",
    "Ads are built from the **default listing** (icon, title, subtitle, screenshots)",
    "**1 app preview video** — the same one as the App Store",
    "Later: **1 CPP per angle** to change the creative served on a keyword",
], size=10.5)
p = para(tf, space_before=8)
_rich(p, "This is the reason iOS store assets get iterated more often than Play ones: "
         "on Apple, the store page **is** the ad.", 10)
tf, _ = card(s, 376.9, 100, 307.5, 230, "Production type & cadence")
bullets(tf, [
    "Follows the ASO cadence, not its own",
    "Iterate after the first search-term data",
    "One CPP per proven high-volume intent",
    "Never ship a CPP with fewer than 3 screenshots",
], size=10.5)
callout(s, 35.6, 345, 640, 40,
        "→  Every euro of Apple Ads spend converts through the ASO assets. "
        "They are the P0 of this deck for a reason.")

# 18 - GAC production
s = slide_base("Google App Campaigns",
               "A diversified asset pool that Google combines across Search, Play, YouTube "
               "and other placements.", ("Product", "Brand"))
tf, _ = card(s, 35.6, 100, 307.5, 244, "Launch production")
p = para(tf, space_after=8)
_rich(p, "A lean initial pool:", 10.5)
bullets(tf, [
    "**12 images in total:**",
    ("sub", "4 square (1:1)"),
    ("sub", "4 landscape (1.91:1)"),
    ("sub", "4 portrait (4:5)"),
    "**4 videos** across orientations",
], size=10.5)
p = para(tf, space_before=8)
_rich(p, "Most of these are adaptations of the ASO sequence and the Meta set, "
         "not new concepts.", 10)
p = para(tf, space_before=6)
_rich(p, "Campaigns are still pending approval — a larger pool before the first data "
         "is production spent blind. We extend it once we know what converts.", 9.5)
tf, _ = card(s, 376.9, 100, 307.5, 244, "What?")
p = para(tf, space_after=6)
run(p, "Product-led assets", size=11, bold=True, color=DARK)
bullets(tf, ["app screen recordings (AI pre-fill, signature)",
             "feature screenshots and mockups"], size=10)
p = para(tf, space_before=8, space_after=6)
run(p, "Benefit-led assets", size=11, bold=True, color=DARK)
bullets(tf, ["état des lieux done in one visit",
             "nothing forgotten, room by room",
             "signed report, no dispute at move-out",
             "UGC / problem-solution videos"], size=10)

# 19 - GAC reuse / cadence
s = slide_base("Google App Campaigns",
               "Reuse and iteration.", ("Product", "Brand"))
tf, _ = card(s, 35.6, 100, 307.5, 210, "Reuse")
p = para(tf, space_after=8)
_rich(p, "Strong reuse from:", 10.5)
bullets(tf, ["ASO screenshots", "app feature recordings",
             "Meta motion design and UGC", "the app preview video"])
tf, _ = card(s, 376.9, 100, 307.5, 210, "Production type & cadence")
bullets(tf, ["**Lean initial production**, then extend",
             "Review performance **every 4 weeks**",
             "Replace assets only when there is enough data",
             "Replace the weak ones, do not rebuild the pool"])
callout(s, 35.6, 325, 640, 60,
        "→  Google needs combinations to optimise. Once the first data lands, the ask goes "
        "from 12 to ~20 images: plan the second batch, do not produce it now.")

# 20 - GAC formats
s = slide_base("Google App Campaigns", "Formats.", ("Product", "Brand"))
tf = txbox(s, 35.6, 96, 300, 18)
p = para(tf, first=True)
run(p, "Image formats", size=12, bold=True, color=DARK)
table(s, 35.6, 122, 300, ["Ratio", "Recommended", "Minimum"],
      [["1:1 square", "**1200 × 1200**", "200 × 200"],
       ["1.91:1 landscape", "**1200 × 628**", "600 × 314"],
       ["4:5 portrait", "**1200 × 1500**", "320 × 400"]],
      [110, 105, 85], row_h=24)
tf = txbox(s, 35.6, 226, 300, 60)
bullets(tf, ["JPG or PNG", "**maximum 5 MB**"], size=10, first=True)
tf = txbox(s, 376.9, 96, 300, 18)
p = para(tf, first=True)
run(p, "Video formats", size=12, bold=True, color=DARK)
table(s, 376.9, 122, 300, ["Orientation", "Ratio", "Resolution"],
      [["Horizontal", "16:9", "1920 × 1080"],
       ["**Vertical**", "**9:16**", "**1080 × 1920**"],
       ["Square", "1:1", "1080 × 1080"]],
      [110, 65, 125], row_h=24)
tf = txbox(s, 376.9, 226, 300, 90)
bullets(tf, ["Practical lengths: **6s**, **10–15s**, **20–30s**",
             "**Vertical first** — mobile and Shorts inventory"], size=10, first=True)
callout(s, 35.6, 330, 640, 40,
        "→  Deliver every video in vertical at minimum. Horizontal and square are the adaptations.")

# 21 - GAC inspirations
s = slide_base("Google App Campaigns",
               "Inspirations: the ad units Google will actually render.", ("Product", "Brand"))
placeholder(s, 35.6, 100, 307.5, 175,
            "SCREENSHOT — simple banner used with headline text (landscape ad unit)")
placeholder(s, 376.9, 100, 307.5, 175,
            "SCREENSHOT — square asset used inside a text ad (Discovery / Search placement)")
tf = txbox(s, 35.6, 285, 640, 90)
bullets(tf, [
    "The headline and description are **managed by us in the campaign setup** — the asset must work "
    "without carrying the full message.",
    "Landscape assets get cropped and overlaid: **keep the subject centered, leave margin**.",
    "Square assets often appear at ~120 px wide: **one readable element, no small text**.",
], size=10, first=True)

# 22 - Meta
s = slide_base("Meta Ads",
               "Not connected yet — the brief starts now so creatives are ready when it is.",
               ("Product", "Brand"))
tf, _ = card(s, 35.6, 100, 307.5, 230, "Launch production")
bullets(tf, [
    "**6 static images** (4:5 and 9:16)",
    "**3 videos** (9:16, 6–15s)",
    "1 UGC-style concept among the videos",
], size=10.5)
p = para(tf, space_before=8)
_rich(p, "Meta is the source the other channels reuse: what is produced here feeds GAC "
         "and the store video.", 10)
p = para(tf, space_before=8)
_rich(p, "**P2** — the AppsFlyer integration is still to be connected. No spend until "
         "the end-to-end tracking check passes.", 10)
tf, _ = card(s, 376.9, 100, 307.5, 230, "What?")
bullets(tf, [
    "Problem / solution: the move-out dispute",
    "Before / after: paper form vs the app",
    "Screen recording of the AI pre-fill",
    "UGC: a landlord filming their own état des lieux",
    "Static: the signed report as proof",
], size=10.5)
callout(s, 35.6, 345, 640, 40,
        "→  Formats: 9:16 first (Reels, Stories), then 4:5 for feed. Same rule as GAC.")

# 23 - next steps
s = slide_base("Next steps", "Who does what, in which order.", ("Product", "Brand"))
cols = ["#", "Step", "Owner", "Blocks"]
cw = [30, 320, 115, 140]
rows = [
    ["1", "Confirm the launch-ready feature list", "Product", "everything"],
    ["2", "Validate the 5-message sequence and its FR wording", "Growth + Brand", "screenshots"],
    ["3", "Produce iOS + Android screenshots, feature graphic", "Brand", "store listing, Apple Ads"],
    ["4", "Produce the app preview video", "Brand", "App Store, Apple Ads"],
    ["5", "Produce the GAC pool (12 images, 4 videos)", "Brand", "Google App Campaigns"],
    ["6", "Capture the competitor listings, complete the benchmark", "Growth", "CPP / CSL phase 2"],
    ["7", "Meta creatives once the integration is connected", "Brand", "Meta launch"],
]
table(s, 24.5, 104, 605, cols, rows, cw, row_h=27)
callout(s, 24.5, 320, 610, 60,
        "→  Steps 1–4 are the launch critical path — step 1 means nothing is shown that users "
        "cannot use today. Steps 5–7 can run in parallel, never before the default listing is signed off.")

prs.save(OUT)
print("written:", OUT, "-", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
