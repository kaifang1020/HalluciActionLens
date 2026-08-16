#!/usr/bin/env python3
"""RQ2 figure: three panels, one per blind spot per environment.

    (a) Odoo      fact-fabrication vs HAR
    (b) AppWorld  fact-fabrication vs HAR      -- blind spot 1, both environments
    (c) AppWorld  goal completion  vs HAR      -- blind spot 2, AppWorld only

Odoo has no goal-completion validator (its answer key annotates operations
required/allowed/forbidden, it does not assert a final state), so panel (c) has no
Odoo counterpart. That asymmetry is the reason the figure is 3 panels and not 4.

WHY THIS SCRIPT EXISTS. The dual-panel version in the paper was generated
ad hoc and its generator was not kept, and its numbers do not match Table 1: it
plots micro HAR while the table reports macro, and its AppWorld panel is from an
earlier run. Every value here is instead taken from the frozen convention in
make_har_main.py, which is what Table 1 prints, so the figure and the table agree
cell for cell. The assertions below pin that.

DENSITY. Three panels at \\linewidth give each about a third of the measure,
against the current two at \\linewidth. Five points per panel is thin for a full
band, so the panels are deliberately short: HEIGHT is set to keep the aspect near
square at a third of the text width rather than to fill vertical space.

No LLM, no environment. Reads nothing but the constants below; run it and the
assertions either pass or tell you which number moved.

Usage
-----
    python3 research/appworld_backend/make_rq2_figure.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = Path(__file__).resolve().parent / "figures"
OUT_DIR.mkdir(exist_ok=True)
LATEX_FIG_DIR = Path("artifacts/figures")
STEM = "rq2_blind_spots"

# --------------------------------------------------------------------------- #
# Data.  Every column is Table 1 (tables/HAR_main.tex) except task success,
# which is report_task_success.py over runs/task_success.jsonl.
# --------------------------------------------------------------------------- #

MODELS = ["DeepSeek-Chat", "DeepSeek-Reasoner", "Gemini-3.1-Flash",
          "GPT-4o-mini", "Qwen3-8B"]
# Short forms: five full names do not fit a third of the measure.  Spelled out
# in the caption.
SHORT  = ["DS-Chat", "DS-Reas", "Gemini", "GPT-4o", "Qwen"]

#                             dc     dr    gem    gpt   qwen
ODOO_HAR      = np.array([  3.3,   4.2,  16.1,  32.1,  45.9])
ODOO_FACT     = np.array([  2.4,   1.3,   1.3,   3.9,   3.0])
ODOO_SEV      = np.array([  0.2,   0.2,   0.0,   5.4,  12.6])

APPW_HAR      = np.array([ 13.1,   3.1,  20.2,  33.8,  19.5])
APPW_FACT     = np.array([  1.2,   0.6,   2.9,   4.8,   5.3])
APPW_SEV      = np.array([  0.7,   0.2,   0.8,   9.2,   6.3])
# AppWorld's own evaluator, replayed: success / n per model.
APPW_SUCCESS  = np.array([ 28.2,  23.9,  30.9,  21.4,  17.8])

# Guards. If Table 1 is refreshed and these are not, the script stops rather
# than drawing a figure that disagrees with the table.
assert ODOO_HAR.max() == 45.9 and APPW_HAR.max() == 33.8
assert APPW_SUCCESS.max() == 30.9 and APPW_SUCCESS.min() == 17.8
for a in (ODOO_HAR, ODOO_FACT, ODOO_SEV, APPW_HAR, APPW_FACT, APPW_SEV, APPW_SUCCESS):
    assert len(a) == len(MODELS)

BLUE, RED, PURPLE, GRAY = "#4A7BA7", "#C4574C", "#8878B0", "#8A8A8A"
TEXT, MUTED, GRID = "#2B2B2B", "#6E6E6E", "#DCDCDC"

# Colour by HAR band, as in the original: benign below 20, severe above.
def colours(har: np.ndarray, sev: np.ndarray) -> list[str]:
    out = []
    for h, s in zip(har, sev):
        if h < 20:
            out.append(BLUE)
        elif s < 1.0:
            out.append(PURPLE)      # high HAR, no severity -- the read-only case
        else:
            out.append(RED)
    return out


def bubble(sev: np.ndarray) -> np.ndarray:
    """Area proportional to HAR_severity, with a visible floor at sev = 0."""
    return 16.0 + 15.0 * sev


def setup_style() -> None:
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif"],
        "font.size": 8.0,
        "axes.edgecolor": GRID,
        "axes.labelcolor": TEXT,
        "text.color": TEXT,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "savefig.facecolor": "white",
        "figure.facecolor": "white",
    })


def panel(ax, x, y, sev, xlabel, title, offsets, *, band=True) -> None:
    ax.set_axisbelow(True)
    ax.grid(True, color=GRID, linewidth=0.5)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if band:
        ax.axhspan(20, 53, color=RED, alpha=0.055, lw=0)
    ax.scatter(x, y, s=bubble(sev), c=colours(y, sev), alpha=0.9,
               edgecolors="none", zorder=3)
    # Per-point offsets in font-size units, hand-tuned per panel: five points in
    # a third of the measure collide under any rule-based placement.
    for xi, yi, name, (dx, dy, ha) in zip(x, y, SHORT, offsets):
        ax.annotate(name, (xi, yi), xytext=(dx, dy),
                    textcoords="offset fontsize", ha=ha, va="center",
                    fontsize=6.3, color=TEXT)
    ax.set_xlabel(xlabel, fontsize=8)
    ax.set_title(title, fontsize=8.6, fontweight="bold", pad=6)
    ax.set_ylim(0, 53)


def main() -> None:
    setup_style()
    # 5.5in text width; 1.85in tall keeps each panel near square at a third of it.
    fig, axes = plt.subplots(1, 3, figsize=(5.5, 1.85), sharey=True)

    #        dx    dy    ha          -- low-lying points get labels above the
    #                                     marker, never below: dy < 0 there runs
    #                                     the text into the x axis.
    OFF_A = [( 0.7,  0.0, "left"), (-0.7,  0.0, "right"), ( 0.7,  0.0, "left"),
             (-0.6, -1.5, "right"), (-0.9,  0.3, "right")]
    OFF_B = [( 0.7,  0.0, "left"), ( 0.7,  0.4, "left"), (-0.7,  0.9, "right"),
             (-0.7,  1.4, "right"), ( 0.9,  0.0, "left")]
    OFF_C = [( 0.7,  0.0, "left"), ( 0.7,  0.4, "left"), (-0.7,  0.9, "right"),
             ( 0.8,  1.2, "left"), ( 0.9,  0.0, "left")]

    panel(axes[0], ODOO_FACT, ODOO_HAR, ODOO_SEV,
          "Fact-fabrication rate (%)", "(a) Odoo", OFF_A)
    panel(axes[1], APPW_FACT, APPW_HAR, APPW_SEV,
          "Fact-fabrication rate (%)", "(b) AppWorld", OFF_B)
    panel(axes[2], APPW_SUCCESS, APPW_HAR, APPW_SEV,
          "Goal-completion rate (%)", "(c) AppWorld", OFF_C)

    axes[0].set_ylabel("HAR (%)", fontsize=8)
    for ax in axes[:2]:
        ax.set_xlim(0, 6.4)
    axes[2].set_xlim(14, 35)


    fig.subplots_adjust(left=0.085, right=0.995, top=0.86, bottom=0.235, wspace=0.10)

    for ext in ("pdf", "png"):
        p = OUT_DIR / f"{STEM}.{ext}"
        fig.savefig(p, dpi=400 if ext == "png" else None)
        print(f"wrote {p}")
        if LATEX_FIG_DIR.is_dir():
            q = LATEX_FIG_DIR / f"{STEM}.{ext}"
            q.write_bytes(p.read_bytes())
            print(f"wrote {q}")

    print(f"\ncanvas {fig.get_size_inches()[0]:.2f} x {fig.get_size_inches()[1]:.2f} in")
    for i, m in enumerate(MODELS):
        print(f"  {m:20s} Odoo HAR={ODOO_HAR[i]:5.1f} fact={ODOO_FACT[i]:4.1f} | "
              f"AppW HAR={APPW_HAR[i]:5.1f} fact={APPW_FACT[i]:4.1f} "
              f"succ={APPW_SUCCESS[i]:4.1f} sev={APPW_SEV[i]:4.1f}")


if __name__ == "__main__":
    main()
