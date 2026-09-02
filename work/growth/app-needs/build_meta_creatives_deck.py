#!/usr/bin/env python3
"""Build "EDL - Meta Creatives.pptx".

Third deck in the EDL series, and the narrowest: `build_edl_deck.py` asked Brand
to build the store listing, `build_creative_deck.py` set the strategy across
Meta / GAC / store, and this one is the production brief for Meta batch A only
— 10 assets, 5 concepts, delivered as one block.

Shape is adapted from "Mobile App - Meta Creatives 1.pptx" (the subscriptions
app deck): one brief slide plus one execution slide per concept, a brief box per
creative, an inspiration board up front. Three deliberate departures from that
source, decided 12/08/2026:

  - no weekly rotation. That deck sequences one angle per week; here all five
    concepts go live together in the same ad set, so the read is between
    concepts and not between weeks. Every "Semaine N" marker is dropped.
  - a fixed five-field brief skeleton (Message / Visual / Must have / Must not
    / Deliverables) instead of free-form bullets, so the five briefs are
    comparable and the must-nots are stated before production, not after.
  - one execution per concept, not two. An earlier cut carried a canonical and
    a divergent execution side by side; the divergent half was dropped on
    12/08. Those five briefs survive in IMAGE-BRIEF.md as an appendix — out of
    the deck, not lost.

**Audience is B2B** — agences immobilières and administrateurs de biens (the
"Agency / pro" variant defined in "EDL - Launch needs", slide 10). This
supersedes the bailleur-privé target the first cut of this deck was written
for, and it is why the copy below no longer matches the C1-C5 copy in
"EDL - Paid creative & store keywords": that set speaks to a private landlord.
Concept structure and evidence still come from that deck; the wording does not.

One consequence worth keeping in view: the Apple Ads and GAC numbers quoted on
the concept board were measured on traffic that is **not segmented by user
type**. They support the concepts as hypotheses; they do not prove any of them
on an agency. The board says so rather than implying otherwise.

Image gaps are pink IMG-NN placeholders; the matching prompts and capture list
live in IMAGE-BRIEF.md. Layout tokens are copied from build_creative_deck.py on
purpose — the three decks are siblings and must look identical. Primitives are
duplicated rather than imported because those scripts build at import time.
"""

import os
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "EDL - Meta Creatives.pptx")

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
GREEN = RGBColor(0x11, 0x94, 0x6A)
RED = RGBColor(0xC2, 0x2E, 0x5C)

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
    color = PURPLE if label in ("Product", "Growth") else PINK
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


def bullets(tf, items, size=10.5, first=False, space_after=4):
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
    for i, chunk in enumerate(text.split("**")):
        if chunk:
            run(p, chunk, size=size, bold=(i % 2 == 1), color=color, italic=italic)


def table(slide, x, y, w, cols, rows, col_w, header=True, size=9.5,
          row_h=22, head_h=24, zebra_until=None, row_heights=None):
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
        rh = row_heights[ri] if row_heights else row_h
        if zebra_until is not None and ri < zebra_until:
            rect(slide, x, cy, w, rh, fill=RGBColor(0xF7, 0xF7, 0xFA))
        cx = x
        for i, cell in enumerate(row):
            tf = txbox(slide, cx + 6, cy + 5, col_w[i] - 12, rh - 6)
            p = para(tf, first=True)
            _rich(p, cell, size)
            cx += col_w[i]
        rect(slide, x, cy + rh, w, 0.75, fill=LINE)
        cy += rh
    return cy


def placeholder(slide, x, y, w, h, label, url=None, blocking=True):
    """Pink and loud when the gap blocks the deck; grey and quiet when it is optional."""
    fill, edge, ink = ((PINKBG, PINK, RED) if blocking
                       else (RGBColor(0xF7, 0xF7, 0xFA), LINE, GREY))
    s = rect(slide, x, y, w, h, fill=fill, line=edge, width=1.5)
    s.line.dash_style = 4
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(6)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run(p, "⬜  " + label, size=9, bold=True, color=ink)
    if url:
        p2 = para(tf, space_before=3)
        p2.alignment = PP_ALIGN.CENTER
        run(p2, url, size=7.5, color=ink)
    return s


def callout(slide, x, y, w, h, text, color=PURPLE):
    tf = txbox(slide, x, y, w, h)
    p = para(tf, first=True)
    _rich(p, text, 11, color=color)
    return tf


def source(slide, x, y, w, text, h=40):
    tf = txbox(slide, x, y, w, h)
    p = para(tf, first=True)
    _rich(p, text, 8, color=GREY, italic=True)
    return tf


def appshot(slide, x, y, filename, h=196):
    """A real app screen, cropped from the live Play listing strip."""
    return slide.shapes.add_picture(os.path.join(HERE, "assets", "app", filename),
                                    Pt(x), Pt(y), height=Pt(h))


# --------------------------------------------------------- concept slide kit

def brief_slide(n, name, hook, primary, ref_file, ref_caption, visual,
                must_have, must_not, deliverables, video=None, note=None):
    """One concept: the reference screen on the left, the five-field brief right."""
    s = slide_base("C%d — %s" % (n, name), "“%s”" % hook, ("Brand",))

    appshot(s, 24.5, 96, ref_file, h=196)
    tf = txbox(s, 24.5, 300, 132, 60)
    p = para(tf, first=True, space_after=2)
    run(p, "Use this screen  👉", size=9.5, bold=True, color=PURPLE)
    p = para(tf, space_after=0)
    run(p, ref_caption, size=8, color=GREY, italic=True)

    x, w = 172, 460
    body_h = 240 if video else 272
    tf, _ = card(s, x, 86, w, body_h)

    p = para(tf, first=True, space_after=1)
    run(p, "Message", size=9, bold=True, color=PURPLE)
    p = para(tf, space_after=1)
    run(p, "Headline (FR)   ", size=8.5, color=GREY)
    run(p, hook, size=10.5, bold=True, color=DARK)
    p = para(tf, space_after=7)
    run(p, "Primary text (FR)   ", size=8.5, color=GREY)
    run(p, primary, size=9.5, color=BODY)

    for label, text, ink in (("Visual", visual, BODY),
                             ("Must have", must_have, BODY),
                             ("Must not", must_not, RED)):
        p = para(tf, space_after=1)
        run(p, label, size=9, bold=True, color=PURPLE)
        p = para(tf, space_after=6)
        _rich(p, text, 9.5, color=ink)

    p = para(tf, space_after=1)
    run(p, "Deliverables", size=9, bold=True, color=PURPLE)
    p = para(tf, space_after=0)
    _rich(p, deliverables, 9.5)

    if video:
        vtf, _ = card(s, x, 332, w, 52)
        p = para(vtf, first=True, space_after=0)
        run(p, "Video 9:16, 6–15s   ", size=9, bold=True, color=TEAL)
        _rich(p, video, 9.5)

    if note:
        source(s, 24.5, 362, 132, note, h=40)
    return s


def execution_slide(n, name, img, title, desc, copy_lines, why, refs):
    """The single execution we are asking for, at the size it deserves."""
    s = slide_base("C%d — %s · execution" % (n, name),
                   "One execution. The message is fixed, the craft is yours.",
                   ("Brand",))
    placeholder(s, 48, 92, 158, 280, img)

    tf, _ = card(s, 236, 92, 424, 280, title, heading_size=14)
    p = para(tf, space_after=10)
    _rich(p, desc, 10.5)

    p = para(tf, space_after=3)
    run(p, "On-image copy (FR)", size=9, bold=True, color=PURPLE)
    for lineitem in copy_lines:
        p = para(tf, space_after=3)
        run(p, "“" + lineitem + "”", size=11, bold=True, color=TEAL)

    p = para(tf, space_before=8, space_after=3)
    run(p, "Why this execution", size=9, bold=True, color=PURPLE)
    p = para(tf, space_after=10)
    _rich(p, why, 9.5)

    p = para(tf, space_after=0)
    run(p, "Reference to attach:  ", size=8.5, bold=True, color=GREY)
    run(p, refs, size=8.5, color=GREY, italic=True)
    return s


# ------------------------------------------------------------------- content

# 1 - cover
s = prs.slides.add_slide(BLANK)
tf = txbox(s, 60, 82, 600, 130)
p = para(tf, first=True, space_after=6)
p.alignment = PP_ALIGN.CENTER
run(p, "EDL App", size=40, bold=True, color=DARK)
p = para(tf, space_after=0)
p.alignment = PP_ALIGN.CENTER
run(p, "Meta Ads creative needs", size=36, bold=True, color=DARK)
tf2 = txbox(s, 60, 232, 600, 30)
p = para(tf2, first=True)
p.alignment = PP_ALIGN.CENTER
run(p, "12/08/2026", size=20, bold=True, color=TEAL)
tf3 = txbox(s, 60, 266, 600, 80)
p = para(tf3, first=True)
p.alignment = PP_ALIGN.CENTER
run(p, "Growth · France · for Brand", size=12, color=GREY)
p = para(tf3, space_before=4)
p.alignment = PP_ALIGN.CENTER
run(p, "Audience: agences immobilières et administrateurs de biens", size=12, bold=True,
    color=PURPLE)
p = para(tf3, space_before=6)
p.alignment = PP_ALIGN.CENTER
run(p, "Five concepts, ten assets, one batch. The concepts are anchored to measured numbers. "
       "The executions are not — that is what this batch is for.",
    size=10, italic=True, color=GREY)

# 2 - the ask
s = slide_base("What we are asking for",
               "Meta batch A. Ten assets, five concepts, delivered as one block.",
               ("Brand",))
cols = ["Asset", "Qty", "Concepts", "Spec", "Original or adaptation"]
cw = [124, 44, 128, 132, 180]
rows = [
    ["**Static 9:16**", "**5**", "C1 · C2 · C3 · C4 · C5", "1080 × 1920",
     "**original** — one per concept"],
    ["**Static 4:5**", "**2**", "C1 · C2", "1080 × 1350", "crop of the 9:16"],
    ["**Video 9:16**", "**3**", "C1 · C2 · C5", "1080 × 1920, 6–15s", "**original**"],
]
table(s, 24.5, 108, 608, cols, rows, cw, row_h=30)
callout(s, 24.5, 224, 610, 28,
        "→  **All five go live together, in the same ad set.** No weekly rotation and no "
        "sequencing: with one concept per week you can never tell the message apart from the "
        "week it ran in. Eight original executions, two crops.")
tf, _ = card(s, 24.5, 256, 296, 118, "Why now")
bullets(tf, [
    "**Meta Android is paused** — only creative is missing",
    "Meta iOS is live, no attributed install yet",
    "Tracking is verified — nothing here waits on it",
], size=9)
tf, _ = card(s, 336.5, 256, 296, 118, "If capacity is short")
bullets(tf, [
    "Drop a **whole concept**, never a format of one that stays",
    "Cut from **C5 upwards** — least paid evidence first",
    "A concept costs ~2 assets; a format costs one and leaves the concept half-delivered",
], size=9)
source(s, 24.5, 380, 520, h=22,
       text="Channel status confirmed by Growth on 07/08/2026 in “EDL - Paid creative & store "
            "keywords”. Asset count and the drop rule come from the same deck, slide 10.")

# 3 - concept board
s = slide_base("Concept board",
               "Five hypotheses live at once. Read the last row before allocating effort.",
               ("Brand", "Growth"))
cols = ["", "C1  L'offre", "C2  Le temps", "C3  La preuve", "C4  La méthode", "C5  L'IA"]
cw = [66, 114, 114, 114, 114, 114]
rows = [
    ["**Angle**", "The trial offer", "Time on site", "Liability", "Standardisation",
     "The AI, shown"],
    ["**Hook (FR)**", "**20 EDL gratuits**", "**Moins de temps sur site**",
     "**Signé, conforme, archivé**", "**La même méthode sur tous vos mandats**",
     "**L'IA rédige, vous validez**"],
    ["**Primary text (FR)**",
     "Testez sur vos 20 prochains états des lieux. Sans abonnement, sans engagement.",
     "Un état des lieux complet réalisé sur place, sans reprise au bureau ni saisie en double.",
     "Signature des deux parties et PDF conforme loi Alur, archivé et retrouvable sur tous vos "
     "mandats.",
     "Pièce par pièce, photo par photo : le même état des lieux, quel que soit le collaborateur "
     "qui le réalise.",
     "Photographiez la pièce : l'app détecte les éléments et rédige la description. Vous "
     "relisez, vous signez."],
    ["**Assets**", "9:16 · 4:5 · video", "9:16 · 4:5 · video", "9:16", "9:16", "9:16 · video"],
    ["**What the data says**",
     "**Strong prior, untested as creative** — “état des lieux gratuit” = 112 of 274 Apple "
     "installs, TTR 21.97% vs 4.64% avg",
     "**Directional** — “enfin simple” in GAC: 45 installs at €0.42, cheapest asset in the "
     "account",
     "**Directional** — the two Best-rated GAC assets: 32 installs at €0.80, and 39 installs",
     "**Weak** — 14 installs at €0.83, small volume. Parity message: nockee owns it today",
     "**No paid evidence** — no AI asset has ever run, either channel. On the store it is "
     "already parity"],
]
table(s, 24.5, 98, 636, cols, rows, cw, size=7.5, head_h=20,
      row_heights=[18, 34, 60, 18, 66])
callout(s, 24.5, 320, 636, 30,
        "→  **None of these numbers was measured on an agency.** They support the concepts as "
        "hypotheses and rank the effort; they do not prove any of them on this audience.")
source(s, 24.5, 352, 636,
       "Concept structure and evidence from “EDL - Paid creative & store keywords”, 07/08/2026, "
       "slides 8, 9 and 12. The FR copy above is new: that deck speaks to a private landlord, "
       "this one to agencies. Apple Ads search terms 1 Apr – 31 Jul 2026; Google Ads asset "
       "report 27 Jul – 7 Aug 2026, 12 days, assets served in combination — directional only, "
       "and not segmented by user type.")

# 4 - inspiration
s = slide_base("Inspiration — the craft level",
               "Six B2B app ads that work. Search patterns, not a brand list.",
               ("Growth",))
INSPO = [
    ("IMG-01 · “gestion locative”", "who already advertises to agencies"),
    ("IMG-02 · “professionnels de l'immobilier”", "the register the audience expects"),
    ("IMG-03 · “logiciel état des lieux”", "closest adjacent software category"),
    ("IMG-04 · “administrateurs de biens”", "the larger end of the buyer set"),
    ("IMG-05 · papernest, own ads", "our brand language, already approved"),
    ("IMG-06 · papernest, own ads", "and how it holds up in 9:16"),
]
for i, (label, why) in enumerate(INSPO):
    col, row = i % 3, i // 3
    x = 24.5 + col * 208
    y = 92 + row * 124
    placeholder(s, x, y, 190, 104, label)
    tf = txbox(s, x, y + 108, 190, 22)
    p = para(tf, first=True)
    _rich(p, why, 8.5, color=GREY, italic=True)
callout(s, 24.5, 348, 636, 30,
        "→  **Craft reference, not message reference.** A fixed list of advertisers would go "
        "stale — Meta's library only keeps ads while they are live. Search by ad text instead, "
        "and take whatever is running well that week.")
source(s, 24.5, 380, 520, h=22,
       text="Meta Ad Library, filters Pays: France + Statut: actives, keyword search on the ad "
            "text. Slots 5–6 come from our own Ads Manager. Growth fills these.")

# 5-6 - C1
brief_slide(
    1, "L'offre", "20 EDL gratuits",
    "Testez sur vos 20 prochains états des lieux. Sans abonnement, sans engagement.",
    "app_01_home.png", "Live Play screenshot 1 — the inspection list",
    "App dashboard with a large **20** badge on the interface. The list has to read as a "
    "portfolio, not as one flat. Brand violet, restrained props.",
    "App icon in frame · the words **EDL gratuits** under the number · a visibly long list of "
    "inspections",
    "**No price, no per-unit comparison, no small print.** Four competitors sit at €4.00 a unit "
    "to the cent — comparing puts us on their ground.",
    "1 × static 9:16  ·  1 × static 4:5 (crop of the 9:16)  ·  1 × video 9:16",
    video="The badge lands on the dashboard and holds. First frame carries the number — no logo "
          "intro, and it has to read muted.",
    note="The one concept without the offer badge: the headline already is the offer.",
)
execution_slide(
    1, "L'offre", "IMG-07",
    "Dashboard + 20 badge",
    "The app dashboard in three-quarter perspective, a rounded **20** badge on the interface, "
    "and the words **EDL gratuits** under the phone. A key ring and a folded document as the "
    "only props. Twenty inspections is roughly a month of real work for an agency — the offer "
    "is a trial at working volume, not a giveaway.",
    ["20 EDL gratuits"],
    "“état des lieux gratuit” is our strongest search term by a distance — 112 of 274 Apple "
    "installs, tap-through 21.97% against a 4.64% average. It has never run as a creative, so "
    "this asset is the first test of the offer as a **message** rather than as a search match.",
    "app_01_home.png",
)

# 7-8 - C2
brief_slide(
    2, "Le temps sur site", "Moins de temps sur site",
    "Un état des lieux complet réalisé sur place, sans reprise au bureau ni saisie en double.",
    "app_01_home.png", "Live Play screenshot 1 — the inspection list",
    "Phone in perspective with the inspection list, next to a matte **3D stopwatch** in the same "
    "restrained material. A key ring low in frame. Reads as a handover, not as a home.",
    "A time object in the brand's 3D language · badge **20 EDL gratuits** low in frame",
    "**No cartoon mascot, no cartoon house, no sparkles.** That register reads as a consumer "
    "app, and credibility is the first thing a professional withholds.",
    "1 × static 9:16  ·  1 × static 4:5 (crop of the 9:16)  ·  1 × video 9:16",
    video="One inspection start to finish in compressed time, elapsed time visible. The point is "
          "the minutes per job, not the ease.",
)
execution_slide(
    2, "Le temps sur site", "IMG-08",
    "Phone + 3D stopwatch",
    "The inspection list on the phone, a matte stopwatch floating beside it at about a third of "
    "the phone's height, a key ring low in frame. No split screen and no paper form: for an "
    "agency the comparison that matters is not app-versus-paper, it is **minutes per job** and "
    "the double entry back at the office that disappears.",
    ["Moins de temps sur site", "20 EDL gratuits"],
    "“L'état des lieux, enfin simple” is the cheapest asset in the whole Google account — 45 "
    "installs at €0.42. The angle converts; on this audience it is re-pointed from relief to "
    "cost per job.",
    "app_01_home.png",
)

# 9-10 - C3
brief_slide(
    3, "La preuve", "Signé, conforme, archivé",
    "Signature des deux parties et PDF conforme loi Alur, archivé et retrouvable sur tous vos "
    "mandats.",
    "app_04_pdf.png", "Live Play screenshot 4 — the finished report",
    "The finished report with both signatures — the object we produce, not the app. Two or three "
    "identical reports behind it, out of focus, suggesting an archive.",
    "Two visible signatures · **loi Alur** legible in frame · badge **20 EDL gratuits**",
    "**No scales, no gavel, no courtroom.** Legal iconography reads as conflict; the whole "
    "argument here is that the conflict does not happen.",
    "1 × static 9:16",
    note="Stays a still on purpose: a signed report is an object, not a process.",
)
execution_slide(
    3, "La preuve", "IMG-09",
    "The signed report, and the archive behind it",
    "The completed report as a crisp object, both signatures visible and clearly distinct, a PDF "
    "badge on the corner, and a few identical reports receding out of focus behind it. For a "
    "private landlord this concept is about their own deposit; for an agency it is about "
    "**liability on someone else's mandate** and finding the document again months later.",
    ["Signé, conforme, archivé", "20 EDL gratuits"],
    "The two Best-rated assets in the Google account are both this angle — “Signature "
    "électronique… loi Alur” at 32 installs, “PDF prêt en quelques minutes” at 39. It is the "
    "best-evidenced concept of the five.",
    "app_04_pdf.png, app_05_signature.png",
)

# 11-12 - C4
brief_slide(
    4, "La méthode", "La même méthode sur tous vos mandats",
    "Pièce par pièce, photo par photo : le même état des lieux, quel que soit le collaborateur "
    "qui le réalise.",
    "app_03_rooms.png", "Live Play screenshot 3 — rooms list with checks",
    "A room checklist mid-progress, and behind it a second phone showing the same checklist at "
    "another address — the same process repeated across properties.",
    "At least five rooms named in French · the green check marks · badge **20 EDL gratuits**",
    "**No “le plus complet”, no “n°1”, no superlative.** 21 ratings against nockee's 158 on iOS "
    "and 189 on Play — a professional checks, and we would lose the check.",
    "1 × static 9:16",
)
execution_slide(
    4, "La méthode", "IMG-10",
    "Two addresses, one checklist",
    "The rooms list mid-progress on the front phone, the same list at a different address on a "
    "second phone behind it. The argument moves from “nothing gets forgotten” to **the junior "
    "produces the same document as the senior** — repeatability across a team, which is what a "
    "manager buys.",
    ["La même méthode sur tous vos mandats", "20 EDL gratuits"],
    "The weakest evidence of the five: 14 installs at €0.83, small volume. It stays in because "
    "nockee owns room-by-room today, and conceding the category's parity message costs more "
    "than one asset.",
    "app_03_rooms.png",
)

# 13-14 - C5
brief_slide(
    5, "L'IA, montrée", "L'IA rédige, vous validez",
    "Photographiez la pièce : l'app détecte les éléments et rédige la description. Vous relisez, "
    "vous signez.",
    "app_02_ai_room.png", "Live Play screenshot 2 — detected elements",
    "The before and the after of one description field, in a single frame: empty with a cursor "
    "on one side, written on the other.",
    "One field visibly going from empty to written · badge **20 EDL gratuits**",
    "**No small text and no robot character.** It must read at thumb size in 9:16, and on this "
    "audience the AI is a reliable tool, not a mascot.",
    "1 × static 9:16  ·  1 × video 9:16",
    video="Screen recording, one take, no cuts: photo taken, fields fill themselves in real "
          "time. The only concept a still cannot prove.",
    note="Same footage feeds the App Store preview video — shoot once, cut twice.",
)
execution_slide(
    5, "L'IA, montrée", "IMG-11",
    "The field writes itself",
    "The room detail screen with one row in focus: description field empty with a cursor on one "
    "side of the frame, the same field written on the other, joined by a subtle motion trail. "
    "The store screenshots put a robot character next to this screen — on an agency that reads "
    "as a toy, so it comes out. **Rédige**, not “écrit”: it is the word the audience uses.",
    ["L'IA rédige, vous validez", "20 EDL gratuits"],
    "No AI asset has ever run in either channel, so there is nothing for or against it in paid. "
    "On the store it is already parity — nockee leads its first screenshot with AI. This is the "
    "exploratory slot, and the first concept to cut if capacity runs short.",
    "app_02_ai_room.png",
)

# 15 - production specs
s = slide_base("Production specs",
               "Authoritative here. Where this deck and the strategy deck differ, this one wins.",
               ("Brand",))
tf, _ = card(s, 24.5, 96, 296, 130, "Statics")
bullets(tf, [
    "**9:16 — 1080 × 1920**, deliver this first",
    "**4:5 — 1080 × 1350**, a crop of the 9:16, not a new layout",
    "JPG or PNG, under 30 MB",
    "One message per frame — never two",
], size=9.5)
tf, _ = card(s, 336.5, 96, 296, 130, "Videos")
bullets(tf, [
    "**9:16 — 1080 × 1920**, 6–15s, MP4 H.264",
    "**Sound-off by default** — the message must survive muted",
    "**First frame carries the hook** — no logo intro",
    "Burned-in FR captions wherever there is speech",
], size=9.5)
tf, _ = card(s, 24.5, 234, 296, 122, "Safe zone")
bullets(tf, [
    "Reels and Stories eat roughly **14% at the top** (account name) and **20% at the bottom** "
    "(CTA, caption)",
    "Nothing readable inside those bands",
    "The badge sits **low but above the dead zone**, never flush to the edge",
], size=9)
tf, _ = card(s, 336.5, 234, 296, 122, "Badge and naming")
bullets(tf, [
    "Badge wording is fixed: **20 EDL gratuits** — same words, same size, same position on "
    "C2, C3, C4, C5",
    "**Absent on C1**, where the headline is already the offer",
    "File naming: **edl_meta_C1_9x16_v1.jpg**",
], size=9)
source(s, 24.5, 364, 520, h=36,
       text="The badge is deliberately short; the full promise is carried by the primary text, "
            "which is always visible on Meta. Identical treatment across concepts is what keeps "
            "the results readable — a badge that changes size between assets is a second "
            "variable nobody declared.")

# 16 - recap and next steps
s = slide_base("Recap & next steps",
               "Ten assets, four steps, one thing that blocks production.",
               ("Brand", "Growth"))
cols = ["", "9:16 static", "4:5 static", "9:16 video"]
cw = [176, 108, 108, 108]
rows = [
    ["**C1  L'offre**", "✓", "✓", "✓"],
    ["**C2  Le temps sur site**", "✓", "✓", "✓"],
    ["**C3  La preuve**", "✓", "—", "—"],
    ["**C4  La méthode**", "✓", "—", "—"],
    ["**C5  L'IA, montrée**", "✓", "—", "✓"],
    ["**Total — 10**", "**5**", "**2**", "**3**"],
]
table(s, 24.5, 96, 500, cols, rows, cw, size=9.5, row_h=22)
tf, _ = card(s, 24.5, 256, 610, 112, "Next steps")
bullets(tf, [
    "**1 · Validate the FR copy word by word** — Growth + Brand — **this is the blocker**",
    "**2 · Produce the five 9:16 statics** — Brand — everything else derives from them",
    "**3 · Crop the two 4:5, cut the three videos** — Brand",
    "**4 · Restart Meta Android** — Growth — waits on step 2, on nothing else",
], size=9.5)
callout(s, 24.5, 372, 520, 30,
        "→  Only step 1 blocks. Tracking is verified, the campaign is built — the artwork is "
        "what is missing.")


# ----------------------------------------------------------------------- out

prs.save(OUT)
print("wrote", OUT, "—", len(prs.slides._sldIdLst), "slides")
