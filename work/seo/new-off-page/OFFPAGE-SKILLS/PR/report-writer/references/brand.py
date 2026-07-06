"""Papernest brand palette + matplotlib styling for report charts.

Colors sourced from work/seo/design-system/design_tokens.css (--cat-* tokens).
Fonts: Avenir (heading/body) / Inter (UI) per design-system; matplotlib falls
back to DejaVu Sans if neither is installed locally — charts still render.
"""

# --- palette (from design_tokens.css) ---
PRIMARY = "#5a52ff"        # --cat-primary-500  (violet, main accent)
PRIMARY_DARK = "#3e38b2"   # --cat-primary-700
PRIMARY_LIGHT = "#8a85ff"  # --cat-primary-400
SECONDARY = "#02c5ae"      # --cat-secondary-500 (teal)
SUCCESS = "#00bc7d"        # --cat-success-500
DESTRUCTIVE = "#ff2056"    # --cat-destructive-500
NAVY = "#212430"           # --cat-navy (primary text)
BLUE_INFO = "#0c68d3"      # --cat-blue-info
GRID = "#e4e4ef"           # light grid (derived from primary-100 family)

# ordered cycle for multi-series charts (brand-first, then accessible contrasts)
SERIES_COLORS = [PRIMARY, SECONDARY, DESTRUCTIVE, BLUE_INFO, PRIMARY_LIGHT, SUCCESS]

FONT_STACK = ["Avenir", "Inter", "DejaVu Sans"]


def apply_style():
    """Apply papernest brand rcParams to matplotlib. Call once before plotting."""
    import matplotlib as mpl

    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": FONT_STACK,
        "text.color": NAVY,
        "axes.edgecolor": NAVY,
        "axes.labelcolor": NAVY,
        "axes.titlecolor": NAVY,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": NAVY,
        "ytick.color": NAVY,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.frameon": False,
        "legend.fontsize": 10,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.prop_cycle": mpl.cycler(color=SERIES_COLORS),
        "figure.dpi": 150,
    })
