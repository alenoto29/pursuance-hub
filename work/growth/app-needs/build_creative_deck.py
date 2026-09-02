#!/usr/bin/env python3
"""Build "EDL - Paid creative & store keywords.pptx".

Successor to build_edl_deck.py, with a different job: that deck asked Brand to
produce the store listing from scratch; this one takes the store visuals as
given and briefs the paid creative (Meta, Google App Campaigns, Apple Ads)
plus the store metadata/keyword rewrite.

Everything in the concept board is anchored to measured evidence:
  - Apple Ads search terms, ad group 2143765178, 1 Apr - 31 Jul 2026
  - Google Ads asset performance report, 27 Jul - 7 Aug 2026
  - Play Console store listing acquisition (249 install clicks, 0 from search)
  - Google Keyword Planner FR, 12 months to Jun 2026 (web volumes, proxy only)

Layout tokens are copied from build_edl_deck.py on purpose: the two decks are
siblings and must look identical. Primitives are duplicated rather than
imported because build_edl_deck.py builds its deck at import time.
"""

import os
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "EDL - Paid creative & store keywords.pptx")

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
          row_h=22, head_h=24, zebra_until=None):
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


def placeholder(slide, x, y, w, h, label, url=None, blocking=True):
    """Pink and loud when the gap blocks the deck; grey and quiet when it is optional."""
    fill, edge, ink = ((PINKBG, PINK, RED) if blocking
                       else (RGBColor(0xF7, 0xF7, 0xFA), LINE, GREY))
    s = rect(slide, x, y, w, h, fill=fill, line=edge, width=1.5)
    s.line.dash_style = 4
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(8)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run(p, "⬜  " + label, size=9.5, bold=True, color=ink)
    if url:
        p2 = para(tf, space_before=3)
        p2.alignment = PP_ALIGN.CENTER
        run(p2, url, size=7.5, color=ink)
    return s


def shots(slide, y, filenames, h=176, x0=24.5, x1=632.5):
    """A row of store captures: one shared height, flush with both margins.

    Height is locked rather than width so the captures share a top and a bottom
    line — their aspect ratios differ by a few percent, and a fixed width would
    leave the bottom edge ragged. Whatever horizontal room is left over is split
    evenly between them, so the outer two sit exactly on the text margins.
    """
    pics = [slide.shapes.add_picture(os.path.join(HERE, "assets", f), Pt(x0), Pt(y), height=Pt(h))
            for f in filenames]
    widths = [pic.width / 12700.0 for pic in pics]
    gap = (x1 - x0 - sum(widths)) / (len(pics) - 1)
    x = x0
    for pic, w in zip(pics, widths):
        pic.left = Pt(x)
        x += w + gap
    return pics


def callout(slide, x, y, w, h, text, color=PURPLE):
    tf = txbox(slide, x, y, w, h)
    p = para(tf, first=True)
    _rich(p, text, 11, color=color)
    return tf


def source(slide, x, y, w, text):
    tf = txbox(slide, x, y, w, 40)
    p = para(tf, first=True)
    _rich(p, text, 8, color=GREY, italic=True)
    return tf


def concept(slide, x, y, w, n, name, hook, evidence, seen, conf, h=118):
    """One concept block: number, name, FR hook, evidence, and how much it is worth."""
    rect(slide, x, y, w, h, fill=WHITE, line=LINE)
    rect(slide, x, y, 3.5, h, fill=PURPLE)
    tf = txbox(slide, x + 14, y + 10, w - 28, h - 20)
    p = para(tf, first=True, space_after=4)
    run(p, "C%d  " % n, size=12.5, bold=True, color=PURPLE)
    run(p, name, size=12.5, bold=True, color=DARK)
    run(p, "     " + conf, size=9, bold=True, color=RED)
    p = para(tf, space_after=4)
    run(p, "“" + hook + "”", size=11, bold=True, color=TEAL)
    p = para(tf, space_after=3)
    _rich(p, "**Visual:** " + seen, 9.5)
    p = para(tf, space_after=0)
    _rich(p, "**Evidence:** " + evidence, 9, color=GREY)


# ------------------------------------------------------------------- content

# 1 - cover
s = prs.slides.add_slide(BLANK)
tf = txbox(s, 60, 88, 600, 130)
p = para(tf, first=True, space_after=6)
p.alignment = PP_ALIGN.CENTER
run(p, "EDL App", size=40, bold=True, color=DARK)
p = para(tf, space_after=0)
p.alignment = PP_ALIGN.CENTER
run(p, "Paid creative & store keywords", size=36, bold=True, color=DARK)
tf2 = txbox(s, 60, 238, 600, 30)
p = para(tf2, first=True)
p.alignment = PP_ALIGN.CENTER
run(p, "07/08/2026", size=20, bold=True, color=TEAL)
tf3 = txbox(s, 60, 274, 600, 40)
p = para(tf3, first=True)
p.alignment = PP_ALIGN.CENTER
run(p, "Growth · France · for Brand", size=12, color=GREY)
p = para(tf3, space_before=6)
p.alignment = PP_ALIGN.CENTER
run(p, "Every concept in this deck is anchored to a measured number. Nothing here is a taste call.",
    size=10, italic=True, color=GREY)

# 2 - the ask
s = slide_base("What we are asking for",
               "One production brief, three channel batches, in this order.",
               ("Brand",))
cols = ["Batch", "What", "Assets", "Owner", "Why first"]
cw = [96, 232, 96, 68, 116]
rows = [
    ["**A — Meta**", "5 statics 9:16, 2 statics 4:5, 3 videos 9:16", "**10**", "Brand",
     "**a paused campaign is waiting**"],
    ["**B — GAC**", "15 images (5 concepts × 3 ratios), 4 videos", "**19**", "Brand",
     "re-crops of batch A"],
    ["**C — Store**", "1 app preview video + screenshot copy rewrite", "**1** + text", "Brand",
     "feeds Apple Ads directly"],
    ["**D — Metadata**", "iOS + Play listing rewrite (text only)", "—", "Growth",
     "no design time needed"],
]
table(s, 24.5, 108, 608, cols, rows, cw, row_h=30)
callout(s, 24.5, 260, 610, 60,
        "→  **30 deliverables, but only 8 original executions.** The other 22 are format "
        "adaptations of the same 5 concepts. If capacity is short, we drop a whole concept — "
        "never a format of one that stays.")
source(s, 24.5, 320, 610,
       "Batch A is sized to restart Meta Android, which is paused waiting for creative. "
       "Batch D needs no Brand time and starts immediately.")

# 3 - where we stand
s = slide_base("Where we stand",
               "Four channels live, one blocked — and the blocker is creative.",
               ("Growth",))
cols = ["Channel", "Status", "What the numbers say"]
cw = [140, 150, 318]
rows = [
    ["**Apple Ads (iOS)**", "**Live**", "274 installs for €160 — €0.58 CPA, 1 Apr → 31 Jul"],
    ["**Google App C. (iOS)**", "**Live**", "Best assets install at €0.42–0.80"],
    ["**Google App C. (Android)**", "**Live**", "Same asset pool, same performance labels"],
    ["**Meta (iOS)**", "Live, no install yet", "Waiting for the first attributed install"],
    ["**Meta (Android)**", "**Paused — needs creative**", "**Tracking already verified. Only assets are missing.**"],
]
table(s, 24.5, 108, 608, cols, rows, cw, row_h=28, zebra_until=0)
callout(s, 24.5, 280, 610, 60,
        "→  Nothing here is blocked by tracking any more. The one campaign that is not running "
        "is not running because **there is nothing to show**.")
source(s, 24.5, 336, 610,
       "Status confirmed by Growth on 07/08/2026. Apple Ads figures: ad group 2143765178, "
       "search terms report, 1 Apr – 31 Jul 2026.")

# 4 - what the data says
s = slide_base("What the data already says",
               "Three months of live search and asset data. Read this before the concepts.",
               ("Growth", "Brand"))
cols = ["Evidence", "Number", "What it means for creative"]
cw = [188, 128, 292]
rows = [
    ["**“état des lieux gratuit”**", "**112 of 274** installs",
     "**Demand for free is real** — in people already searching"],
    ["…its tap-through rate", "**21.97%** vs 4.64% avg", "4.7× the campaign average"],
    ["Headline **“enfin simple”**", "45 installs @ **€0.42**",
     "Simplicity beats every other angle tested"],
    ["Description **PDF + loi Alur**", "32 installs, **Best**", "Compliance is a conversion argument"],
    ["Headline **“Protégez votre caution”**", "35 clicks, **0 installs**", "The deposit-fear angle did not convert"],
    ["Description **“caution sans litige”**", "**€13.95** per install", "Same angle, same result, twice"],
    ["Play **organic search installs**", "**0** of 249", "The Play listing is invisible in search"],
]
table(s, 24.5, 96, 608, cols, rows, cw, row_h=25, zebra_until=2)
source(s, 24.5, 298, 610,
       "**Play listing** = our product page on Google Play: title, short description, long "
       "description. Play ranks it on the whole text, the way Google ranks a web page — so this "
       "is SEO in prose, not a creative job, which is why it sits in batch D and costs Brand nothing.")
callout(s, 24.5, 322, 610, 48,
        "→  **What this data is, and is not.** It measures search intent and store conversion. "
        "It does not measure creative effectiveness — the free credits appear in **zero** live "
        "assets, so nothing here proves the offer works as a message. On an interruption "
        "surface, every concept in this deck is still unproven.")
source(s, 24.5, 364, 610,
       "Apple Ads search terms 1 Apr – 31 Jul 2026 (€159.99, 274 installs). Google Ads asset "
       "performance 27 Jul – 7 Aug 2026 — 12 days, small volumes, assets served in combination, "
       "so per-asset attribution is directional. Play Console store listing acquisition, "
       "249 install clicks.")

# 5 - two stores, two models
s = slide_base("The two stores optimise different things",
               "Same assets, two ranking philosophies — this decides where each keyword goes.",
               ("Brand", "Growth"))
tf, _ = card(s, 35.6, 100, 307.5, 210, "Apple App Store — precision")
bullets(tf, [
    "Ranks on **explicit fields only**: App Name, Subtitle, Keyword field",
    "**The description is not indexed at all** — it is pure conversion",
    "Screenshot copy is a **certain CVR lever**; that Apple also indexes it by OCR is a "
    "**practitioner hypothesis, not documented by Apple**",
    ("note", "So: never waste a character repeating a word across two fields."),
])
tf, _ = card(s, 376.9, 100, 307.5, 210, "Google Play — coverage")
bullets(tf, [
    "Ranks on **semantic analysis of the whole listing**: title, both descriptions, reviews",
    "**Screenshot text is not indexed**, but drives conversion hard",
    "Long description carries the topical weight",
    ("note", "So: on Play the keywords live in prose, not in a field."),
])
callout(s, 35.6, 326, 640, 50,
        "→  **0 of 249 Play install clicks came from Play search.** On Android we are not "
        "losing a ranking battle — we are not in it. That is a long-description problem, "
        "not a creative one.")

# 6 - the words users use
s = slide_base("The words users actually use",
               "Verbatim from paid search terms, our own reviews, and competitor reviews.",
               ("Brand",))
tf, _ = card(s, 35.6, 96, 307.5, 244, "What they type")
bullets(tf, [
    "**état des lieux gratuit** — our top converting term",
    "**état des lieux modèle** — 5,000/month, an intent we do not address",
    "état des lieux **entrée** · **sortie** · **meublé**",
    "**checklist location appartement** — 10 installs at €0.45",
    "inventaire logement · état des lieux photo",
    ("note", "Web volumes are a proxy: store intent is narrower and more transactional."),
], size=10)
tf, _ = card(s, 376.9, 96, 307.5, 244, "What they write")
bullets(tf, [
    "“la seule app d'état des lieux **gratuite** qui m'ai permis de faire l'état des "
    "lieux **en quelques minutes**”  — our 5★",
    "“Quel **gain de temps** et en plus c'est une **sécurité**”  — nockee 5★",
    "“elle **plante en permanence**”  — LOCKimmo 1★",
    "“au moindre **bug** tout se complique”  — Startloc 1★",
    ("note", "Two of the eight apps in the category sit at 3.2 and 2.7. Reliability is an "
             "open angle, but no longer the whole story: five competitors are above 4.6."),
], size=10)
callout(s, 35.6, 352, 640, 40,
        "→  Users say **gratuite** and **en quelques minutes** unprompted. Those are C1 and C2.")

# 7 - competitive landscape
s = slide_base("Who we are up against",
               "Eight French état des lieux apps, read on both stores on 10/08/2026.",
               ("Brand",))
cols = ["App", "Subtitle", "iOS", "Android", "Price", "Position"]
cw = [116, 130, 58, 58, 122, 124]
rows = [
    ["**Etats des lieux by papernest**", "Etat des lieux immo, facile !", "**5.0** (21)",
     "live", "4.99€ / 19.99€ — **20 free**", "**the only free credits**"],
    ["nockee", "États des lieux immobilier", "4.8 (**158**)", "4.9 (**189**)",
     "**3.49€** / 19.99€", "the landlord's app, cheapest per unit"],
    ["Keyturn", "États des lieux **avec IA**", "4.8 (**120**)", "4.8 (31)",
     "**0€ particuliers** · pro 19.99€ **HT** / 5",
     "**segments by user** — AI billed apart"],
    ["Edouard", "Décrivez, Signez, Envoyez", "5.0 (55)", "4.8 (**168**)",
     "4.99€ / 19.99€ / 29.99€ · **34.99€/mo**", "AI, particuliers + pros"],
    ["ZIIIMO 4", "États des lieux professionnels", "4.7 (56)", "—",
     "5.99€ / 19.99€ / 36.99€", "credits, same model as ours"],
    ["ImmoPad", "La gestion biens en main", "4.6 (**918**)", "yes",
     "quote, no public price", "B2B: administrateurs de biens, syndics"],
    ["Startloc", "États des lieux professionnels", "3.2 (25)", "yes", "**290€/year**",
     "B2B: agencies, notaries, bailiffs"],
    ["Etat des lieux facile", "—", "2.7 (3)", "—", "free", "tablet-first, unmaintained"],
]
table(s, 24.5, 94, 608, cols, rows, cw, row_h=25, size=8.5, zebra_until=1)
callout(s, 24.5, 322, 610, 44,
        "→  **Every app in the category is free to download** — that is not our differentiator. "
        "Four of them charge 19.99€ for five inspections, 4.00€ each, to the cent. "
        "**Our 20 free credits are the only thing nobody else offers today** — and nothing stops "
        "a credit competitor from copying them. It is a promotion, not a moat.")
source(s, 24.5, 366, 610,
       "Keyturn quotes its paid tiers HT: 19.99€ HT is 23.99€ TTC, so on a five-pack we are "
       "cheaper, not at parity — and it meters AI separately, 0.07–0.10€ a token. ImmoPad has "
       "the most ratings in the category (918) but sells to property administrators, not to our "
       "user. Android ratings read off Google Play, not from a console.")

# 8 - competitor store pages 1
s = slide_base("What their store pages look like — 1/2",
               "Captures to paste before this goes out. Growth fills these, not Brand.",
               ("Growth",))
shots(s, 92, ["store_papernest.png", "store_nockee.png", "store_keyturn.png"])
callout(s, 24.5, 288, 610, 60,
        "→  **Nobody leads on the offer — including us.** Our first screenshot says "
        "“nouvelle génération”, nockee's says “assistés par l'IA”, Keyturn's says "
        "“Simple & rapide”. Three apps, two promises: AI and speed. Price and free credits "
        "appear on none of them.")
source(s, 24.5, 348, 610,
       "That is the gap the screenshot rewrite takes. On iOS this strip is what a searcher sees "
       "before reading a single word of any description, and the offer is the one message the "
       "category has left unclaimed on it.")

# 9 - competitor store pages 2
s = slide_base("What their store pages look like — 2/2",
               "The pro end of the category, and the one app that never left Apple.",
               ("Growth",))
shots(s, 92, ["store_edouard.png", "store_ziiimo.png", "store_immopad.png"])
callout(s, 24.5, 288, 610, 60,
        "→  **The pro end does not sell on its screenshots at all:** ZIIIMO and ImmoPad both open "
        "on raw UI — no headline, no promise. Edouard is the outlier: lifestyle photography, and "
        "a subtitle that is a verb sequence instead of the category name. It still holds 5.0 on iOS.")
source(s, 24.5, 348, 610,
       "Five of the seven apps that have a subtitle open it with “États des lieux”, ours "
       "included — the most valuable indexed field on iOS, spent by most of the category on the "
       "same three words. ZIIIMO is iPhone / iPad / Mac only; every other app here is on Android too.")

# 8 - concept board 1
s = slide_base("Concept board — 1/2",
               "Five hypotheses, four different strengths of evidence. None of them is a safe bet.",
               ("Brand",))
concept(s, 24.5, 96, 608, 1, "L'offre — 20 offerts", "Vos 20 premiers états des lieux offerts",
        "“état des lieux gratuit” = 112 of 274 Apple installs, TTR 21.97% vs 4.64%. That is "
        "**demand and store conversion**, measured on people already searching — not proof "
        "that the offer works as a creative message.",
        "The app screen with a large “20” badge. No price, no comparison, no small print.",
        "STRONG PRIOR · UNTESTED AS CREATIVE")
concept(s, 24.5, 222, 608, 2, "La simplicité — enfin simple", "L'état des lieux, enfin simple",
        "Same headline in GAC: 45 installs at €0.42, cheapest asset in the account. Users "
        "repeat “en quelques minutes” unprompted in reviews.",
        "Split screen: the paper form and the pile of photos vs one phone screen. Or a timer.",
        "DIRECTIONAL EVIDENCE")
callout(s, 24.5, 356, 610, 30,
        "→  GAC evidence is directional, not clean: mixed inventory, uncontrolled combinations.")

# 9 - concept board 2
s = slide_base("Concept board — 2/2", "Same weight on the page as C1 and C2. Different weight of evidence.",
               ("Brand",))
concept(s, 24.5, 92, 608, 3, "La preuve — conforme et signé",
        "PDF conforme loi Alur, signé par les deux parties",
        "Both Best-rated GAC assets: “Signature électronique… loi Alur” 32 installs at €0.80, "
        "“PDF prêt en quelques minutes” 39 installs.",
        "The finished PDF with both signatures. A document, not an app screen.",
        "DIRECTIONAL EVIDENCE", h=90)
concept(s, 24.5, 190, 608, 4, "La méthode — pièce par pièce, en photos",
        "Pièce par pièce, photo par photo. Rien n'est oublié.",
        "14 installs at €0.83, small volume. Parity message: nockee owns it today and we "
        "cannot concede it.",
        "Room-by-room progression, photos filling in as it goes.",
        "WEAK EVIDENCE", h=90)
concept(s, 24.5, 288, 608, 5, "L'IA, montrée",
        "Photographiez la pièce. L'app la décrit pour vous.",
        "No AI asset has ever run, in either channel — nothing for or against **in paid**. "
        "On the store it is already parity, not white space: nockee leads its first screenshot "
        "with it and shows the detection running on a real kitchen. One take, no cuts.",
        "Screen recording: photo taken, fields filling themselves in, real time.",
        "EXPLORATORY · NO PAID EVIDENCE", h=90)

# 10 - volume derivation
s = slide_base("How the asset count is built",
               "5 concepts × the formats each channel needs. Nothing is a round number.",
               ("Brand",))
cols = ["Channel", "Format", "Concepts", "Assets", "Original or adaptation"]
cw = [110, 140, 92, 76, 190]
rows = [
    ["**Meta** (batch A)", "9:16 static", "C1–C5", "**5**", "**original**"],
    ["", "4:5 static", "C1, C2", "2", "crop of the 9:16"],
    ["", "9:16 video 6–15s", "C1, C2, C5", "**3**", "**original**"],
    ["**GAC** (batch B)", "1:1 / 1.91:1 / 4:5", "C1–C5", "**15**", "re-crop of batch A"],
    ["", "video 9:16 + 1:1", "C1, C2, C5", "4", "re-cut of batch A"],
    ["**Store** (batch C)", "app preview ≤30s", "C5 + C3 footage", "1", "assembly, no new shoot"],
]
table(s, 24.5, 104, 608, cols, rows, cw, row_h=25, zebra_until=3)
callout(s, 24.5, 310, 610, 60,
        "→  **8 original executions. 22 adaptations.** Cutting a concept removes ~6 assets; "
        "cutting a format removes one and leaves the concept half-delivered. "
        "Cut concepts, from C5 upwards.")

# 11 - Meta production
s = slide_base("Meta Ads — batch A",
               "The batch that restarts a paused campaign. Produce this first.",
               ("Brand",))
tf, _ = card(s, 35.6, 100, 307.5, 224, "Production ask")
bullets(tf, [
    "**5 statics 9:16** — one per concept (C1–C5)",
    "**2 statics 4:5** — C1 and C2 only, feed placements",
    "**3 videos 9:16, 6–15s** — C1, C2, C3",
    "Sound-off by default: **the message must survive muted**",
    "First frame carries the hook — no logo intro",
], size=10.5)
p = para(tf, space_before=8)
_rich(p, "Deliver 9:16 first. Every other ratio is a crop of it.", 10)
tf, _ = card(s, 376.9, 100, 307.5, 224, "Android vs iOS")
bullets(tf, [
    "**Same assets on both.** The split lives in the ad sets, not in production",
    "iOS ads point to the App Store page, Android to Play: **the promise on the ad must "
    "match the first screenshot of the store it lands on**",
    "iOS measurement is thinner (SKAdNetwork, consent) → read iOS results later and looser",
    ("note", "Only if the two OS diverge on the same creative do we produce OS-specific "
             "variants — that is a batch 2 decision, not a batch A cost."),
], size=10)
callout(s, 35.6, 340, 640, 40,
        "→  Meta is the source the other channels re-cut. What is shot here becomes GAC and "
        "the store preview video.")

# 12 - Meta copy
s = slide_base("Meta Ads — copy",
               "French copy per concept. Proposal from Growth, to validate with Brand.",
               ("Brand",))
cols = ["#", "Primary text (FR)", "Headline (FR)"]
cw = [34, 380, 194]
rows = [
    ["**C1**", "Vos 20 premiers états des lieux sont offerts. Pas d'abonnement, pas de papier.",
     "**20 états des lieux offerts**"],
    ["**C2**", "Un état des lieux complet, fait en quelques minutes, depuis votre téléphone.",
     "**L'état des lieux, enfin simple**"],
    ["**C3**", "Signature électronique des deux parties et PDF conforme, prêt en quelques minutes.",
     "**Signé, conforme, archivé**"],
    ["**C4**", "Pièce par pièce, photo par photo : votre état des lieux ne laisse rien de côté.",
     "**Rien n'est oublié**"],
    ["**C5**", "Photographiez la pièce : l'app détecte les éléments et rédige la description.",
     "**L'IA écrit, vous validez**"],
]
table(s, 24.5, 104, 608, cols, rows, cw, row_h=30, zebra_until=2)
callout(s, 24.5, 314, 610, 60,
        "→  Every asset also carries the **offer badge**: “20 états des lieux offerts”. "
        "It is not a sixth concept, it is a permanent layer — the number is confirmed "
        "permanent, so it can be baked into the artwork.")

# 13 - GAC production
s = slide_base("Google App Campaigns — batch B",
               "A pool Google can recombine. Mostly re-crops of batch A.",
               ("Brand",))
tf = txbox(s, 35.6, 96, 300, 18)
p = para(tf, first=True)
run(p, "Image formats", size=12, bold=True, color=DARK)
table(s, 35.6, 122, 300, ["Ratio", "Recommended", "Assets"],
      [["1:1 square", "**1200 × 1200**", "5"],
       ["1.91:1 landscape", "**1200 × 628**", "5"],
       ["4:5 portrait", "**1200 × 1500**", "5"]],
      [110, 105, 85], row_h=24)
tf = txbox(s, 35.6, 226, 300, 70)
bullets(tf, ["JPG or PNG, **max 5 MB**",
             "One concept per asset, **never two messages in one frame**"], size=10, first=True)
tf = txbox(s, 376.9, 96, 300, 18)
p = para(tf, first=True)
run(p, "Video formats", size=12, bold=True, color=DARK)
table(s, 376.9, 122, 300, ["Orientation", "Ratio", "Resolution"],
      [["**Vertical**", "**9:16**", "**1080 × 1920**"],
       ["Square", "1:1", "1080 × 1080"],
       ["Horizontal", "16:9", "1920 × 1080"]],
      [110, 65, 125], row_h=24)
tf = txbox(s, 376.9, 226, 300, 70)
bullets(tf, ["Lengths: **6s**, **10–15s**", "Vertical first — mobile and Shorts inventory"],
        size=10, first=True)
callout(s, 35.6, 300, 640, 76,
        "→  Two rules that come from how Google actually renders these: landscape assets get "
        "**cropped and overlaid with our headline** — keep the subject centred and leave margin. "
        "Square assets often appear ~120 px wide — **one readable element, no small text**.")

# 14 - GAC copy, keep/kill/add
s = slide_base("Google App Campaigns — text assets",
               "12 days of directional data, enough to act on. Keep four, kill three, add four.",
               ("Growth",))
cols = ["", "Asset (FR)", "Result", "Action"]
cw = [30, 330, 132, 116]
rows = [
    ["", "L'état des lieux, enfin simple", "45 inst · **€0.42**", "**Keep**"],
    ["", "Signature électronique incluse. PDF conforme loi Alur…", "32 inst · Best", "**Keep**"],
    ["", "PDF prêt en quelques minutes", "39 inst · Best", "**Keep**"],
    ["", "Réalisez votre état des lieux pièce par pièce…", "14 inst · €0.83", "**Keep**"],
    ["", "Protégez votre caution", "35 clicks · **0 inst**", "**Kill**"],
    ["", "Documentez chaque pièce… caution sans litige", "**€13.95** / inst", "**Kill**"],
    ["", "Entrée ou sortie, fait simple", "**€16.50** / inst", "**Kill**"],
    ["", "20 états des lieux offerts  ·  État des lieux gratuit", "new — offer layer", "**Add**"],
    ["", "Modèle état des lieux gratuit  ·  Sans abonnement, sans papier", "new — search intent", "**Add**"],
]
table(s, 24.5, 100, 608, cols, rows, cw, row_h=21, zebra_until=4)
callout(s, 24.5, 318, 610, 64,
        "→  Headlines max 30 characters, descriptions max 90 — every line above already fits. "
        "**No asset in the account mentions the free credits**: cheapest fix in this deck. "
        "And **“modèle” is a text asset, never a visual** — App Campaigns also serve on Google "
        "Search, where that web intent is real; on a Meta feed it is not.")

# 15 - Apple Ads
s = slide_base("Apple Ads — no new assets, three fixes",
               "On iOS the store page is the ad. The work here is media, not design.",
               ("Growth",))
tf, _ = card(s, 35.6, 96, 307.5, 240, "What to change now")
bullets(tf, [
    "**Contain Search Match.** 4,158 impressions (33% of all), €27.53 (17% of spend), "
    "CPA €1.53 — 2.6× the average — on terms like “granboard”, “annette k”, “the place”. "
    "Move it to its own low-bid discovery ad group and negative the junk",
    "**Fund what works.** “état des lieux gratuit” delivers 41% of installs at €0.46",
    "**Buy the category's brand terms.** “nockee” already shows up as a search term against us",
], size=10)
tf, _ = card(s, 376.9, 96, 307.5, 240, "What Brand owes Apple Ads")
bullets(tf, [
    "**Zero new assets.** Ads are built from the live listing",
    "**1 app preview video** — the same one as the App Store (batch C)",
    "**Screenshot copy** — see next slide: on iOS it is both conversion and ranking",
    "Later: **one CPP per angle** — gratuit / modèle / pro — built by reordering existing "
    "screenshots, no new shoot",
], size=10)
callout(s, 35.6, 350, 640, 40,
        "→  €160 spent, 274 installs, €0.58 each. This channel is already the cheapest we have "
        "and it runs entirely on assets we are not asking anyone to produce.")

# 16 - screenshot wording
s = slide_base("Store screenshots — the copy",
               "We keep the visuals. We rewrite what is written on them.",
               ("Brand",))
cols = ["#", "Job", "Proposed on-screenshot copy (FR)", "Why"]
cw = [26, 108, 288, 186]
rows = [
    ["1", "**The offer**", "Vos 20 premiers états des lieux offerts", "**Our top converting search term**"],
    ["2", "**Speed**", "Dictez. L'IA pré-remplit votre état des lieux", "Cheapest angle in GAC"],
    ["3", "**Method**", "Pièce par pièce, photo par photo", "Parity with nockee"],
    ["4", "**Proof**", "PDF conforme, signé par les deux parties", "Best-rated asset in GAC"],
    ["5", "**Reach**", "Entrée et sortie, même sans réseau", "Covers two uncovered keywords"],
]
table(s, 24.5, 104, 608, cols, rows, cw, row_h=28, zebra_until=1)
callout(s, 24.5, 296, 610, 80,
        "→  The offer leads because **that is what converts**. One caveat on iOS: in search "
        "results the app preview plays ahead of the screenshots, so the **poster frame** — not "
        "screenshot 1 — is the first thing seen. Both carry the offer. Separately, and this is a "
        "**practitioner hypothesis, not an Apple rule**, writing the literal word "
        "**gratuit / offerts** may also feed iOS search relevance: we do it for the conversion, "
        "the ranking would be a bonus we cannot promise.")
source(s, 24.5, 360, 610,
       "Copy is a Growth proposal, to validate word by word with Brand. It replaces the wording "
       "currently on the live screenshots — same layouts, same artwork.")

# 17 - preview video
s = slide_base("App preview video — batch C",
               "One video, three destinations. The only new store asset we ask for.",
               ("Brand",))
tf, _ = card(s, 35.6, 96, 307.5, 232, "Brief")
bullets(tf, [
    "**15 to 30 seconds** — Apple rejects anything under 15s. Mostly footage "
    "captured inside the app",
    "**Must work with the sound off** — Apple autoplays muted",
    "**Must loop without a visible cut** — it autoplays and repeats, so the last "
    "frame has to sit next to the first",
    "Story: empty inspection → dictation → AI fills it in → signature → PDF",
    "Opens on the result, not on the logo",
    "**Poster frame — Apple takes the frame at 0:05** unless we pick another. "
    "That single still has to carry “20 offerts” on its own",
    ("note", "Portrait 886×1920, H.264, max 30 fps, under 500 MB."),
], size=9.5)
tf, _ = card(s, 376.9, 96, 307.5, 232, "Where it is used")
bullets(tf, [
    "App Store listing (iOS)",
    "**Apple Ads** — served inside the ad, no separate production",
    "Re-cut to 6s and 10–15s for **GAC** and **Meta**",
    ("note", "Same footage as the C2 and C3 Meta videos: shoot once, cut three times."),
    ("plain", ""),
    "**It plays before the screenshots** in App Store search results — the poster "
    "frame is the first thing a searcher sees, ahead of screenshot 1",
], size=9.5)
callout(s, 35.6, 336, 640, 44,
        "→  Google Play promo video stays out of scope — it is a YouTube link, low priority, "
        "and it is not what is blocking anything.")

# 18 - keyword strategy
s = slide_base("Keyword strategy",
               "Where each word is allowed to live, and what we know about it.",
               ("Growth",))
tf, _ = card(s, 35.6, 96, 307.5, 244, "What we are working from")
bullets(tf, [
    "**Apple Ads search terms** — real App Store queries, with installs. Our only "
    "store-native search data",
    "**Google Ads asset report** — which message converts, not which query",
    "**Keyword Planner FR** — web volumes only, **a proxy**: état des lieux 50k/mo, "
    "modèle 5k, entrée 5k, sortie 5k, dépôt de garantie 5k",
    "**Competitor listings and reviews** — the words users write themselves",
    ("note", "App Campaigns expose no search terms at all. On Android we are blind to query "
             "level and read intent from Play acquisition instead."),
], size=10)
tf, _ = card(s, 376.9, 96, 307.5, 244, "The rule that follows")
bullets(tf, [
    "**iOS:** every indexed character is scarce. A word used in the App Name must never "
    "reappear in the Subtitle or the Keyword field",
    "**Android:** keywords live in prose. The long description carries the topical weight — "
    "and today it delivers **zero** search installs",
    "**Web volume ≠ store intent.** dépôt de garantie has 5,000 searches a month and lost "
    "twice in ads. High volume is not permission",
], size=10)
callout(s, 35.6, 352, 640, 40,
        "→  One keyword set, two grammars: fields on Apple, sentences on Google.")

# 19 - metadata iOS
s = slide_base("Metadata proposal — iOS",
               "Two of the three indexed fields currently repeat the same three words.",
               ("Growth",))
cols = ["Field", "Today", "Proposed", "Gain"]
cw = [92, 190, 210, 116]
rows = [
    ["**App Name** (30)", "Etats des lieux by papernest — 28", "unchanged (fix the accent: **États**)",
     "already optimal"],
    ["**Subtitle** (30)", "**Etat des lieux immo, facile !** — 29", "**20 offerts : modèle PDF signé** — 29",
     "**+4 new keywords**"],
    ["**Keywords** (100)", "98 chars, **9 wasted on spaces**, repeats *etat lieux*",
     "**rewritten in full below** — exactly 100", "**+9 new keywords**"],
    ["**Promo Text** (170)", "unused", "carries the offer, **editable without App Review**",
     "seasonal lever"],
]
table(s, 24.5, 104, 608, cols, rows, cw, row_h=30, zebra_until=1)
rect(s, 24.5, 254, 608, 36, fill=RGBColor(0xF7, 0xF7, 0xFA), line=LINE)
tf = txbox(s, 32.5, 262, 592, 24)
p = para(tf, first=True)
run(p, "Keywords → ", size=9, bold=True, color=GREY)
run(p, "gratuit,sortie,entrée,locataire,propriétaire,bailleur,caution,garantie,meublé,"
       "inventaire,constat,edl", size=10, bold=True, color=DARK)
callout(s, 24.5, 298, 610, 60,
        "→  The current keyword field has no **gratuit**, no **sortie**, no **entrée**, no "
        "**modèle** — the four terms our own data says matter most. It does have *mandataire* "
        "and *immobilier*, which have never produced an install.")
source(s, 24.5, 348, 610,
       "Description is not indexed on iOS and is left alone, except that it should mention the "
       "20 free inspections — today it does not, anywhere.")

# 20 - metadata Play
s = slide_base("Metadata proposal — Google Play",
               "The listing with zero search installs. Text only, no design time.",
               ("Growth",))
cols = ["Field", "Job", "Proposal"]
cw = [128, 178, 302]
rows = [
    ["**Title** (30)", "Brand + primary intent", "États des lieux by papernest"],
    ["**Short desc** (80)", "The promise, with the offer", "**20 états des lieux offerts. Pré-remplis par l'IA, signés, en PDF.**"],
    ["**Long desc** (4000)", "**Semantic coverage — the field Play actually reads**",
     "Rewritten around: entrée · sortie · modèle · PDF · dépôt de garantie · locataire · "
     "propriétaire bailleur · meublé · photos · signature électronique · loi Alur · gratuit"],
]
table(s, 24.5, 108, 608, cols, rows, cw, row_h=44)
callout(s, 24.5, 272, 610, 60,
        "→  **249 install clicks, 229 from ads, 20 from explore, 0 from search.** Every "
        "organic install on Android is currently coming from somewhere other than someone "
        "looking for what we do. Front-load the promise in the opening lines — for clarity and "
        "conversion, which are certain; we are **not** claiming Play weights the first "
        "250 characters more heavily.")
source(s, 24.5, 332, 610,
       "The current Play title, short and long description are still to be pulled from the Play "
       "Console — the public page could not be read automatically. The proposal above stands "
       "on its own, but the before/after comparison is missing until then.")

# 21 - keyword landing map
s = slide_base("Where each keyword lands",
               "One term, several homes — and some homes are forbidden.",
               ("Growth", "Brand"))
cols = ["Keyword (FR)", "iOS field", "Play field", "Creative", "Evidence"]
cw = [128, 118, 118, 120, 124]
rows = [
    ["**gratuit / offerts**", "Subtitle + Keywords", "Short + Long desc", "**Every asset**", "112 installs"],
    ["**modèle**", "Subtitle", "Long desc", "**GAC text only**", "5,000/mo web"],
    ["**entrée · sortie**", "Keywords", "Long desc", "Screenshot 5", "low volume, cheap"],
    ["**PDF · signature**", "Subtitle", "Long desc", "C3", "Best-rated asset"],
    ["**caution · dépôt**", "Keywords **only**", "Long desc", "**not in creative**", "0 installs in ads"],
    ["**pièce par pièce**", "—", "Long desc", "C4", "parity with nockee"],
    ["**IA / pré-remplissage**", "—", "Long desc", "**C5, shown not said**", "**never tested**"],
]
table(s, 24.5, 104, 608, cols, rows, cw, row_h=26, zebra_until=2)
callout(s, 24.5, 316, 610, 70,
        "→  Read the **caution** row carefully: the term stays in the metadata, because people "
        "do search it, and stays out of the creative, because it does not convert when we "
        "interrupt them with it. Same word, opposite decision, depending on whether the user "
        "came looking or not.")

# 22 - captures
s = slide_base("The one thing I could not read",
               "Everything else in this deck is sourced. This is not.",
               ("Growth",))
placeholder(s, 24.5, 100, 300, 150,
            "SCREENSHOT — our Play listing: title, short description, current screenshots",
            "play.google.com/store/apps/details?id=com.papernest.edlbypapernest", blocking=False)
tf = txbox(s, 344, 100, 290, 150)
bullets(tf, [
    "The Play page does not render for automated reading — **the current Play title, short and "
    "long description have to be copied out of the Play Console by hand**",
    "Until then the Play metadata slide has a proposal but no before/after",
], size=10, first=True)
tf = txbox(s, 24.5, 272, 608, 100)
bullets(tf, [
    "Competitor store pages are **captures for illustration** and live on the two “what their "
    "store pages look like” slides. Their text, ratings and prices were read directly and are "
    "quoted on the landscape slide — the images add nothing the argument depends on",
    "**Nothing else in this deck is waiting on a screenshot.** It can be sent as it is",
], size=10, first=True)

# 23 - next steps
s = slide_base("Next steps", "Who does what, in which order, and what each one unblocks.",
               ("Brand", "Growth"))
cols = ["#", "Step", "Owner", "Unblocks"]
cw = [26, 318, 108, 156]
rows = [
    ["1", "Validate the 5 concepts and the FR copy", "**Brand + Growth**", "everything below"],
    ["2", "Produce batch A — 10 Meta assets", "**Brand**", "**restarts Meta Android**"],
    ["3", "Rewrite iOS Subtitle, Keywords, Promo Text", "**Growth**", "iOS search, no design time"],
    ["4", "Pull the Play listing text, rewrite the long description", "**Growth**", "Play search — currently 0"],
    ["5", "Contain Search Match, refund the winning keywords", "**Growth**", "17% of Apple spend"],
    ["6", "Produce batch B — 19 GAC assets", "**Brand**", "GAC pool diversity"],
    ["7", "Rewrite the screenshot copy, produce the preview video", "**Brand**", "store CVR, Apple Ads, CPP"],
]
table(s, 24.5, 104, 608, cols, rows, cw, row_h=25, zebra_until=2)
callout(s, 24.5, 312, 610, 76,
        "→  Steps 3, 4 and 5 need **no Brand time at all** and can start today. Step 2 is the "
        "only one with a campaign waiting behind it. Step 1 is a meeting, not a deliverable — "
        "if it slips, everything else slips with it.")

# 24 - how we judge
s = slide_base("How we will judge these",
               "CPI cannot be the answer when the first 20 uses are free.",
               ("Growth",))
cols = ["Stage", "Metric", "Have it today?"]
cw = [116, 336, 156]
rows = [
    ["**Acquisition**", "CPI, by asset and by concept", "**yes** — paid-daily"],
    ["**Activation**", "install → first inspection completed", "**yes** — paid-daily"],
    ["**Free usage**", "credits consumed within 7 and 30 days", "**no**"],
    ["**Monetisation**", "first paid transaction, time to pay, CAC per payer", "**no**"],
    ["**Scale**", "CAC per payer vs expected value", "**no**"],
]
table(s, 24.5, 100, 608, cols, rows, cw, row_h=24, zebra_until=2)
callout(s, 24.5, 250, 610, 66,
        "→  **This does not block production** — creative is reversible and it buys learning. "
        "It blocks one thing only: **calling a creative a “winner” and scaling it on CPI alone**. "
        "A cheap install can be someone who came for 20 free inspections and never pays.")
tf = txbox(s, 24.5, 322, 608, 60)
bullets(tf, [
    "**Review at 4 weeks.** Replace the weakest asset, do not rebuild the pool — Google needs "
    "stable combinations. **Kill rule:** above 3× pool median CPI with ≥50 clicks",
    "**iOS reads later and noisier** (SKAdNetwork, consent): judge iOS on direction, "
    "Android on numbers. Day-0 ROAS ≈ 0 is the offer working, not the campaign failing",
], size=9.5, first=True)

# ------------------------------------------------------- the 19-slide cut

# Slides that are written and kept in this file but left out of the version
# circulated for review. Delete a title from this list to bring its slide back;
# nothing has to be rewritten.
CUT = [
    "Where we stand",
    "The words users actually use",
    "Apple Ads — no new assets, three fixes",
    "Where each keyword lands",
    "The one thing I could not read",
    "Next steps",
    "How we will judge these",
]


def drop(prs, titles):
    wanted = set(titles)
    lst = prs.slides._sldIdLst
    for sld_id, slide in list(zip(list(lst), list(prs.slides))):
        title = next((sh.text_frame.paragraphs[0].text for sh in slide.shapes
                      if sh.has_text_frame and sh.text_frame.paragraphs[0].text.strip()), "")
        if title in wanted:
            wanted.discard(title)
            prs.part.drop_rel(sld_id.rId)
            lst.remove(sld_id)
    if wanted:
        raise SystemExit("CUT titles never matched a slide: %s" % sorted(wanted))


drop(prs, CUT)

prs.save(OUT)
print("written:", OUT, "-", len(prs.slides._sldIdLst), "slides")
