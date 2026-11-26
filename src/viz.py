"""Shared chart style for notebooks and report figures (light theme, slide-friendly).

Colours follow a validated reference palette: categorical slots 1-3 pass colour-vision
checks together. Each colour always means the same thing across the project:
blue = applicants with a bureau record, orange = applicants with no bureau record.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from cycler import cycler
from matplotlib.ticker import PercentFormatter

from src.config import FIGURES_DIR

COLORS = {
    "blue": "#2a78d6",
    "orange": "#eb6834",
    "aqua": "#1baf7a",
    "text": "#0b0b0b",
    "text_secondary": "#52514e",
    "muted": "#898781",
    "grid": "#e1e0d9",
    "axis": "#c3c2b7",
    "surface": "#fcfcfb",
}

SEG_HISTORY = "Has bureau record"
SEG_THIN = "No bureau record (thin-file)"
SEGMENT_ORDER = [SEG_HISTORY, SEG_THIN]
SEGMENT_COLORS = {SEG_HISTORY: COLORS["blue"], SEG_THIN: COLORS["orange"]}


def apply_style() -> None:
    """Recessive grid and axes, thin marks, text in ink colours rather than series colours."""
    mpl.rcParams.update(
        {
            "figure.facecolor": COLORS["surface"],
            "axes.facecolor": COLORS["surface"],
            "savefig.facecolor": COLORS["surface"],
            "axes.edgecolor": COLORS["axis"],
            "axes.labelcolor": COLORS["text_secondary"],
            "axes.titlecolor": COLORS["text"],
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.labelsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": COLORS["grid"],
            "grid.linewidth": 0.8,
            "xtick.color": COLORS["muted"],
            "ytick.color": COLORS["muted"],
            "xtick.labelcolor": COLORS["text_secondary"],
            "ytick.labelcolor": COLORS["text_secondary"],
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "legend.frameon": False,
            "legend.fontsize": 8,
            "legend.labelcolor": COLORS["text_secondary"],
            "lines.linewidth": 2,
            "lines.markersize": 5,
            "axes.prop_cycle": cycler(color=[COLORS["blue"], COLORS["orange"], COLORS["aqua"]]),
            "figure.dpi": 100,
        }
    )


def percent_axis(ax, axis: str = "x", decimals: int = 0) -> None:
    """Format an axis holding rates (0-1) as percentages."""
    target = ax.xaxis if axis == "x" else ax.yaxis
    target.set_major_formatter(PercentFormatter(xmax=1, decimals=decimals))


def save_fig(fig, name: str) -> Path:
    """Save a figure for slides and reports as reports/figures/<name>.png."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURES_DIR / f"{name}.png"
    fig.savefig(path, dpi=200, bbox_inches="tight")
    return path
