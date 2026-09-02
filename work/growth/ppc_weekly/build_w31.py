#!/usr/bin/env python3
"""Build the W31 2026 PPC weekly slide as a native, fully editable PPTX.

Every element is a real PowerPoint shape (text boxes, a table, a picture) so the
deck stays editable after import. Run from this folder:

    <venv>/bin/python build_w31.py

Numbers come from work/growth/paid-daily/outputs/daily_latest.csv
(range 2026-05-11 -> 2026-08-02, paid channels only).
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
SHOT = HERE / "Screenshot 2026-08-03 at 14.39.23.png"
OUT = HERE / "Weekly PPC - W31 2026 - App EDL.pptx"

INK = RGBColor(0x11, 0x11, 0x11)
MUTED = RGBColor(0x5F, 0x63, 0x68)
BLUE = RGBColor(0x1A, 0x73, 0xE8)
TEAL = RGBColor(0x17, 0xC4, 0xA8)
LINE = RGBColor(0xDA, 0xDC, 0xE0)
HEAD_BG = RGBColor(0xF1, 0xF3, 0xF4)
FONT = "Arial"

# channel, live since, spend, installs, CPI
TABLE = [
    ("Channel", "Live since", "Spend", "Installs", "CPI"),
    ("Apple Ads — iOS", "13 May", "€163.12", "280", "€0.58"),
    ("Google Ads — Android", "27 Jul", "€146.71", "211", "€0.70"),
    ("Google Ads — iOS", "27 Jul", "€97.90", "4", "€24.47"),
    ("Meta — Android", "29 Jul", "n/a", "2", "n/a"),
    ("Meta — iOS", "running", "n/a", "0", "n/a"),
    ("Total paid", "13 May", "€407.73", "497", "€0.82"),
]
COL_W = [2.50, 1.15, 1.15, 1.00, 0.90]  # inches


def textbox(slide, x, y, w, h):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    return tf


def para(tf, text, size, bold=False, color=INK, first=False, space_before=0,
         space_after=2, level=0, bullet=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    p.level = level
    run = p.add_run()
    run.text = ("• " if bullet else "") + text
    f = run.font
    f.name = FONT
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = color
    return p


def rich(tf, parts, size, first=False, space_before=0, space_after=2, bullet=False):
    """parts = [(text, bold, color), ...] rendered in one paragraph."""
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    if bullet:
        parts = [("• ", False, INK)] + list(parts)
    for text, bold, color in parts:
        run = p.add_run()
        run.text = text
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return p


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank

    # accent bar
    from pptx.enum.shapes import MSO_SHAPE

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.44),
                                 Inches(0.17), Inches(0.64))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()
    bar.shadow.inherit = False

    tf = textbox(slide, 0.58, 0.30, 8.0, 0.5)
    para(tf, "Executive Summary Growth", 27, bold=True, first=True)
    tf = textbox(slide, 0.58, 0.82, 8.0, 0.3)
    para(tf, "APP EDL — PAID RECAP · W31 2026", 10, bold=True, first=True)

    tf = textbox(slide, 0.58, 1.14, 7.6, 0.25)
    para(tf, "All paid data since campaign start (13 May – 2 Aug 2026) · market FR",
         10, color=MUTED, first=True)

    # ---------- results table ----------
    tf = textbox(slide, 0.58, 1.50, 7.6, 0.28)
    para(tf, "\U0001F4CA Results by channel — since launch", 13, bold=True, color=BLUE, first=True)

    left, top = Inches(0.58), Inches(1.84)
    width = Inches(sum(COL_W))
    height = Inches(0.30 * len(TABLE))
    gt = slide.shapes.add_table(len(TABLE), len(TABLE[0]), left, top, width, height)
    table = gt.table
    table.first_row = True
    table.horz_banding = False
    for i, w in enumerate(COL_W):
        table.columns[i].width = Inches(w)

    for r, row in enumerate(TABLE):
        table.rows[r].height = Inches(0.28)
        for c, val in enumerate(row):
            cell = table.cell(r, c)
            cell.text = val
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.05)
            cell.margin_top = cell.margin_bottom = 0
            cell.fill.solid()
            cell.fill.fore_color.rgb = HEAD_BG if r == 0 else RGBColor(0xFF, 0xFF, 0xFF)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
            for run in p.runs:
                run.font.name = FONT
                run.font.size = Pt(10.5 if r == 0 else 11)
                run.font.bold = (r == 0 or r == len(TABLE) - 1)
                run.font.color.rgb = INK if r != 0 else MUTED

    y = 1.84 + 0.30 * len(TABLE) + 0.06
    tf = textbox(slide, 0.58, y, 7.6, 0.42)
    para(tf, "Installs = native platform export (source of truth for delivery); Meta installs "
             "come from AppsFlyer, its cost is not imported yet. Apple & Meta to 2 Aug, Google "
             "split by campaign from the Google Ads report 27 Jul – 3 Aug.",
         9, color=MUTED, first=True)

    # ---------- channel status ----------
    y += 0.54
    tf = textbox(slide, 0.58, y, 7.6, 2.6)
    para(tf, "\U0001F3AC Channel status", 13, bold=True, color=BLUE, first=True, space_after=4)
    rich(tf, [("Apple Ads — iOS: ", True, INK),
              ("live since 13 May, our longest series. Cheapest CPI (€0.58) and the only channel "
               "with a purchase so far. Attribution gap to close: AppsFlyer sees 56 of 280 "
               "installs.", False, INK)], 10.5, bullet=True)
    rich(tf, [("Google Ads — Android (EDL Playstore): ", True, INK),
              ("the volume driver — €146.71, 211 installs, CPI €0.70. Downstream events still "
               "thin (13 registrations, 2 credits used).", False, INK)], 10.5, bullet=True)
    rich(tf, [("Google Ads — iOS (EDL iOS): ", True, INK),
              ("€97.90 spent for 4 installs (CPI €24.47), 18.7k impressions but 2.3% CTR, and "
               "0 installs attributed in AppsFlyer. Still in bidding learning — to fix before "
               "scaling.", False, INK)], 10.5, bullet=True)
    rich(tf, [("Meta — Android: ", True, INK),
              ("installs received ", False, INK), ("and tracked", True, INK),
              (" in AppsFlyer → tracking validated. Campaign ", False, INK),
              ("paused on purpose", True, INK),
              (" to rework the creatives before spending more.", False, INK)], 10.5, bullet=True)
    rich(tf, [("Meta — iOS: ", True, INK),
              ("waiting for the first conversion to confirm it is tracked end to end, then same "
               "process as Android (validate → pause → optimise creatives).",
               False, INK)], 10.5, bullet=True)
    rich(tf, [("Meta spend is not in the table: ", True, INK),
              ("cost is not imported yet on that channel.", False, INK)], 10.5, bullet=True)

    # ---------- right column: dashboard ----------
    rx = 8.45
    tf = textbox(slide, rx, 1.50, 4.35, 0.28)
    para(tf, "\U0001F4C8 Why we built our own dashboard", 13, bold=True, color=BLUE, first=True)

    tf = textbox(slide, rx, 1.84, 4.35, 1.5)
    rich(tf, [("AppsFlyer does not import costs", True, INK),
              (" — no ROI360 on our plan, so spend never lands next to attribution.",
               False, INK)], 10, first=True, bullet=True, space_after=3)
    rich(tf, [("So we join three sources ourselves: ", False, INK),
              ("AppsFlyer", True, INK), (" (installs, events, attribution) + ", False, INK),
              ("native channel exports", True, INK), (" (spend, impressions, clicks) + ", False, INK),
              ("our database", True, INK), (" (registrations, credits, revenue).", False, INK)],
         10, bullet=True, space_after=3)
    rich(tf, [("Result: one daily view per platform × channel × campaign with CPI, "
               "cost per registration, cost per credit and ROI — impossible inside "
               "AppsFlyer alone.", False, INK)], 10, bullet=True)

    pic_top = 3.55
    pic_w = 4.35
    pic_h = pic_w * 959 / 1916
    slide.shapes.add_picture(str(SHOT), Inches(rx), Inches(pic_top),
                             width=Inches(pic_w), height=Inches(pic_h))
    pic = slide.shapes[-1]
    pic.line.color.rgb = LINE
    pic.line.width = Pt(0.75)

    tf = textbox(slide, rx, pic_top + pic_h + 0.05, pic_w, 0.2)
    p = para(tf, "Growth dashboard · AppsFlyer + channels + internal DB", 8,
             color=MUTED, first=True)
    p.alignment = PP_ALIGN.RIGHT

    # ---------- next steps ----------
    ny = pic_top + pic_h + 0.32
    tf = textbox(slide, rx, ny, 4.35, 1.1)
    para(tf, "✅ Next step", 13, bold=True, color=BLUE, first=True, space_after=4)
    rich(tf, [("Finish setting up all the uploads from AppsFlyer to the channels",
               True, INK),
              (" (conversion / event postbacks to Google Ads, Meta and Apple Ads) so every "
               "platform can optimise on real downstream events, not installs only.",
               False, INK)], 10, bullet=True)

    tf = textbox(slide, 12.45, 7.1, 0.6, 0.22)
    p = para(tf, "50", 9, color=MUTED, first=True)
    p.alignment = PP_ALIGN.RIGHT

    prs.save(str(OUT))
    print("wrote", OUT)


if __name__ == "__main__":
    build()
