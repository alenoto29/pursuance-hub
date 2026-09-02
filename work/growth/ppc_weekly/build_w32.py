#!/usr/bin/env python3
"""Build the W32 2026 PPC weekly slide as a native, fully editable PPTX.

Every element is a real PowerPoint shape (text boxes, a table) so the deck stays
editable after import. Run from this folder:

    ../app-needs/.venv/bin/python build_w32.py

Numbers are week-over-week: W32 = 3-9 Aug, W31 = 27 Jul - 2 Aug, both read from
work/growth/paid-daily/outputs/daily_2026-08-10.csv (single run, so the two weeks
are directly comparable). Meta is excluded from the table: paused on both
platforms, and its cost is a manual estimate rather than an import.
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE / "Weekly PPC - W32 2026 - App EDL.pptx"

INK = RGBColor(0x11, 0x11, 0x11)
MUTED = RGBColor(0x5F, 0x63, 0x68)
BLUE = RGBColor(0x1A, 0x73, 0xE8)
TEAL = RGBColor(0x17, 0xC4, 0xA8)
HEAD_BG = RGBColor(0xF1, 0xF3, 0xF4)
WEEK_BG = RGBColor(0xF8, 0xF9, 0xFA)
FONT = "Arial"

METRICS = ("Spend", "Installs", "Cost / install", "Registrations", "Cost / reg.")

# channel, then (W31, W32) per metric
ROWS = [
    ("Apple Ads — iOS",
     ("€18.73", "€11.00"), ("45", "23"), ("€0.42", "€0.48"), ("29", "13"), ("€0.65", "€0.85")),
    ("Google Ads — Android",
     ("€132.65", "€149.72"), ("262", "164"), ("€0.51", "€0.91"), ("13", "26"), ("€10.20", "€5.76")),
    ("Google Ads — iOS",
     ("€88.39", "€145.63"), ("25", "12"), ("€3.54", "€12.14"), ("0", "0"), ("n/a", "n/a")),
    ("Total paid (excl. Meta)",
     ("€239.77", "€306.35"), ("332", "199"), ("€0.72", "€1.54"), ("42", "39"), ("€5.71", "€7.86")),
]
LABEL_W = 1.70
VALUE_W = 0.61
COL_W = [LABEL_W] + [VALUE_W] * (2 * len(METRICS))  # 7.80 total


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


def fill_cell(cell, text, size, bold, color, align, bg):
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = cell.margin_right = Inches(0.04)
    cell.margin_top = cell.margin_bottom = 0
    cell.fill.solid()
    cell.fill.fore_color.rgb = bg
    p = cell.text_frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank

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
    para(tf, "APP EDL — PAID RECAP · W32 2026", 10, bold=True, first=True)

    tf = textbox(slide, 0.58, 1.14, 7.8, 0.25)
    para(tf, "W32 = 3–9 Aug 2026 · W31 = 27 Jul – 2 Aug 2026 · market FR",
         10, color=MUTED, first=True)

    # ---------- results table ----------
    tf = textbox(slide, 0.58, 1.50, 7.8, 0.30)
    para(tf, "\U0001F4CA Results by channel — W32 vs W31", 15, bold=True, color=BLUE, first=True)

    n_rows = 2 + len(ROWS)
    n_cols = len(COL_W)
    gt = slide.shapes.add_table(n_rows, n_cols, Inches(0.58), Inches(1.84),
                                Inches(sum(COL_W)), Inches(0.44 * n_rows))
    table = gt.table
    table.first_row = True
    table.horz_banding = False
    for i, w in enumerate(COL_W):
        table.columns[i].width = Inches(w)

    # two-level header: metric spanning both weeks, then W31 / W32
    table.cell(0, 0).merge(table.cell(1, 0))
    for m in range(len(METRICS)):
        table.cell(0, 1 + 2 * m).merge(table.cell(0, 2 + 2 * m))

    table.rows[0].height = Inches(0.34)
    table.rows[1].height = Inches(0.30)

    fill_cell(table.cell(0, 0), "Channel", 10, True, MUTED, PP_ALIGN.LEFT, HEAD_BG)
    for m, label in enumerate(METRICS):
        fill_cell(table.cell(0, 1 + 2 * m), label, 10, True, MUTED, PP_ALIGN.CENTER, HEAD_BG)
        fill_cell(table.cell(1, 1 + 2 * m), "W31", 9, False, MUTED, PP_ALIGN.RIGHT, WEEK_BG)
        fill_cell(table.cell(1, 2 + 2 * m), "W32", 9, True, INK, PP_ALIGN.RIGHT, WEEK_BG)

    for r, row in enumerate(ROWS, start=2):
        is_total = (r == n_rows - 1)
        table.rows[r].height = Inches(0.44)
        fill_cell(table.cell(r, 0), row[0], 11, is_total, INK, PP_ALIGN.LEFT,
                  RGBColor(0xFF, 0xFF, 0xFF))
        for m, (prev, cur) in enumerate(row[1:]):
            fill_cell(table.cell(r, 1 + 2 * m), prev, 11, False, MUTED, PP_ALIGN.RIGHT,
                      RGBColor(0xFF, 0xFF, 0xFF))
            fill_cell(table.cell(r, 2 + 2 * m), cur, 11, True, INK, PP_ALIGN.RIGHT,
                      WEEK_BG)

    # ---------- channel status ----------
    y = 1.84 + 0.34 + 0.30 + 0.44 * len(ROWS) + 0.40
    tf = textbox(slide, 0.58, y, 7.8, 3.0)
    para(tf, "\U0001F3AC Channel status — what moved this week", 15, bold=True, color=BLUE,
         first=True, space_after=7)
    rich(tf, [("Apple Ads — iOS: ", True, INK),
              ("spend cut to €11 (−41%) so installs followed (45 → 23). Still the best funnel "
               "of the mix — 13 registrations on 23 installs — but it is budget-limited, not "
               "demand-limited.", False, INK)], 12, bullet=True, space_after=9)
    rich(tf, [("Google Ads — Android (EDL Playstore): ", True, INK),
              ("the switch is already visible. Spend +13%, installs 262 → 164, cost per install "
               "€0.51 → €0.91 — but registrations ", False, INK), ("13 → 26", True, INK),
              (" and cost per registration ", False, INK),
              ("€10.20 → €5.76 (−44%)", True, INK),
              (". Fewer installs, twice the sign-ups: exactly the trade we wanted.",
               False, INK)], 12, bullet=True, space_after=9)
    rich(tf, [("Google Ads — iOS (EDL iOS): ", True, INK),
              ("worst line of the week. Spend +65% and impressions 17.1k → 32.7k, yet installs "
               "25 → 12 and cost per install €3.54 → €12.14, with still ", False, INK),
              ("0 installs attributed in AppsFlyer", True, INK),
              (" — an iOS attribution problem (SKAdNetwork / consent), not a delivery one.",
               False, INK)], 12, bullet=True, space_after=9)
    rich(tf, [("Meta — iOS & Android: ", True, INK),
              ("wound down as planned and ", False, INK), ("paused", True, INK),
              (" on both platforms, so it is out of the table above. €141.72 spent on iOS "
               "returned 0 attributed installs; Android stopped after €6.05. Back on only "
               "with the new creatives.", False, INK)], 12, bullet=True)

    # ---------- right column: what changed ----------
    rx = 8.72
    rw = 4.05
    tf = textbox(slide, rx, 1.50, rw, 0.30)
    para(tf, "\U0001F527 What changed this week", 15, bold=True, color=BLUE, first=True)

    tf = textbox(slide, rx, 1.90, rw, 3.3)
    rich(tf, [("Google Ads Android — conversion goal switched from ", False, INK),
              ("install", True, INK), (" to in-app ", False, INK), ("sign_up", True, INK),
              (". We were buying a large volume of installs that never registered. The bidding "
               "now optimises on the event that actually matters, and the first week already "
               "shows it: registrations doubled while installs dropped.", False, INK)],
         12, first=True, bullet=True, space_after=12)
    rich(tf, [("Deck sent to Design", True, INK),
              (" covering ASO improvements for the store listing (screenshots, icon, store "
               "keywords) and new creatives across all paid channels — creatives are the main "
               "lever left on Meta and Google.", False, INK)],
         12, bullet=True, space_after=12)
    rich(tf, [("All uploads confirmed working", True, INK),
              (" — the AppsFlyer → channel conversion / event uploads are live and validated "
               "on Google Ads, Apple Ads and Meta. This closes last week's next step.",
               False, INK)], 12, bullet=True)

    # ---------- next steps ----------
    tf = textbox(slide, rx, 5.42, rw, 0.32)
    para(tf, "✅ Next steps", 15, bold=True, color=BLUE, first=True)

    tf = textbox(slide, rx, 5.86, rw, 1.3)
    rich(tf, [("Judge the new ", False, INK), ("sign_up", True, INK),
              (" goal on cost per registration, not cost per install — cost per install is "
               "expected to rise.", False, INK)], 12, first=True, bullet=True, space_after=10)
    rich(tf, [("Fix iOS attribution", True, INK),
              (" (Google iOS and Meta iOS both at 0 attributed installs) before adding any "
               "budget there.", False, INK)], 12, bullet=True)

    tf = textbox(slide, 12.45, 7.1, 0.6, 0.22)
    p = para(tf, "51", 9, color=MUTED, first=True)
    p.alignment = PP_ALIGN.RIGHT

    prs.save(str(OUT))
    print("wrote", OUT)


if __name__ == "__main__":
    build()
