"""Draw slide figures from one results_summary folder (the CSVs written by `analysis`).

Usage (matplotlib is not a project dependency, so pull it in for this run only):

    uv run --with matplotlib python scripts/plot_results.py results_summary/2026-11-30

Writes PNG (200 dpi) and SVG to <folder>/figures/, with titles, and the same figures
without titles to <folder>/figures/no_titles/ for slides that carry their own title.
Every rate is shown in %. Error bars are 95% cluster-bootstrap intervals from the CSVs;
LoRA conditions show one dot per training seed instead, with a bar at the seed mean.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

# Chart chrome and palette (light mode). Categorical order validated for colour-vision
# deficiency; the base judge is a deliberate neutral gray (the reference everything is
# compared with), and every setup is also named on its axis, so colour is never alone.
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SETUPS = ["base", "rubric", "plain", "augmented"]
SETUP_LABEL = {"base": "Base judge", "rubric": "Rubric prompt", "plain": "LoRA\n(plain)", "augmented": "LoRA\n(augmented)"}
SETUP_COLOR = {"base": "#666666", "rubric": "#f47230", "plain": "#257de0", "augmented": "#00b894"}
SIZES = [0.5, 1.5, 7.0, 14.0]
SIZE_COLOR = {0.5: "#84b9f3", 1.5: "#338ced", 7.0: "#1b64be", 14.0: "#0e3d7e"}  # ordinal blue ramp
EDITS = ["neutral_whitespace", "strip_markdown", "format_bullets", "lengthen_filler", "content_removal"]
EDIT_LABEL = {
    "neutral_whitespace": "Whitespace\n(no-op)",
    "strip_markdown": "Strip\nMarkdown",
    "format_bullets": "Convert to\nbullets",
    "lengthen_filler": "Add filler\n(longer)",
    "content_removal": "Remove\ncontent",
}
AUG_EDITS = {"strip_markdown", "format_bullets"}  # the edits used in augmented LoRA training data

CI_NOTE = "Error bars: 95% cluster-bootstrap CI (1,000 draws)."
SEED_NOTE = "LoRA: one dot per training seed (n = 3); horizontal bar = mean of seeds."
DEGENERATE = "Qwen2.5-0.5B is omitted: it answers A on every judgment (DECISIONS #4)."
CEILING_NOTE = ("Dotted line: best possible agreement on these votes, scored by a judge that always picks the majority's "
                "answer (100% on unanimous pairs, less on split votes).")
MT_CEILING_NOTE = ("MT-Bench's ceiling is high because 647 of 1,518 comparisons have one human vote, which caps at 100%; "
                   "with two or more votes it is 93%.")
H4_DATA = "Judge: Qwen2.5-1.5B-Instruct. Audit = held-out HelpSteer2 audit pairs; MT-Bench = never used for training or tuning."

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 12,
    "text.color": INK,
    "axes.edgecolor": AXIS,
    "axes.labelcolor": INK2,
    "axes.titlecolor": INK,
    "axes.titlesize": 13,
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "xtick.labelcolor": INK,
    "legend.frameon": False,
    "svg.fonttype": "none",
    "savefig.dpi": 200,
})
PCT = FuncFormatter(lambda v, _: f"{v:g}%")
PP = FuncFormatter(lambda v, _: f"{v:+g}" if v else "0")


# ---------------------------------------------------------------- data


def load(folder: Path) -> dict[str, pd.DataFrame]:
    tables = {name: pd.read_csv(folder / f"{name}.csv") for name in ("h1", "h2", "h3", "h4", "h4_seeds", "cost")}
    for name in ("h1", "h2", "h3", "h4", "cost"):
        t = tables[name]
        parts = t.run.str.split(" / ", expand=True)
        t["model"], t["prompt"], t["condition"] = parts[0], parts[1], parts[2]
        t["size"] = t.model.str.extract(r"-([\d.]+)B-")[0].astype(float)
        t["setup"] = np.select(
            [t.prompt == "rubric_v1", t.condition == "base", t.condition.str.startswith("plain"),
             t.condition.str.startswith("augmented")],
            ["rubric", "base", "plain", "augmented"], default="other")
        for col in ("estimate", "ci_low", "ci_high"):
            if col in t:
                t[col] = t[col] * 100
    ceiling = folder / "agreement_ceiling.csv"
    if ceiling.exists():   # written next to the tables; later analysis runs also put these rows in h3/h4.csv
        c = pd.read_csv(ceiling)
        tables["ceiling"] = dict(zip(c[c.measure == "agreement_ceiling"].source,
                                     c[c.measure == "agreement_ceiling"].ceiling * 100))
    replay = folder / "replay.csv"
    if replay.exists():   # written by `run_all.sh analysis` when replay runs exist
        r = pd.read_csv(replay)
        r["size"] = r.run.str.extract(r"-([\d.]+)B-")[0].astype(float)
        for col in ("estimate", "ci_low", "ci_high"):
            r[col] = r[col] * 100
        tables["replay"] = r
    return tables


def has(t: pd.DataFrame, prefix: str, **match) -> bool:
    """Whether any row's measure starts with `prefix` (and matches the other columns): new measures may be absent."""
    return bool(rows(t, **match).measure.str.startswith(prefix).any())


def ceiling_value(t: dict, source: str) -> float | None:
    """Best possible agreement (%) for a source ("h1h3", "audit", "mt_bench"), or None when not computed."""
    table = t["h3"] if source == "h1h3" else rows(t["h4"], source=source)
    r = table[table.measure == "agreement_ceiling"]
    if len(r):
        return float(r.estimate.iloc[0])
    return t.get("ceiling", {}).get(source)


def draw_ceiling(ax, value, x):
    """Dotted line at the best possible agreement, labelled just below its right end."""
    ax.axhline(value, color=INK2, linestyle=":", linewidth=1.5, zorder=1)
    ax.annotate(f"best possible ({value:.0f}%)", (x, value), xytext=(0, -4), textcoords="offset points",
                ha="right", va="top", fontsize=10, color=INK2)


def rows(t: pd.DataFrame, **match) -> pd.DataFrame:
    mask = np.ones(len(t), dtype=bool)
    for col, val in match.items():
        mask &= (t[col] == val).to_numpy()
    return t[mask]


# ---------------------------------------------------------------- drawing helpers


def draw_estimate(ax, x, r: pd.DataFrame, color, *, filled=True, label=None, value_label=True, horizontal=False,
                  spread=0.09, half_width=0.2):
    """One point with its CI, or (several seed rows) seed dots plus a bar at their mean."""
    face = color if filled else "white"
    if len(r) == 1:
        est, lo, hi = r.estimate.iloc[0], r.ci_low.iloc[0], r.ci_high.iloc[0]
        err = [[est - lo], [hi - est]]
        if horizontal:
            ax.errorbar(est, x, xerr=err, fmt="o", color=color, mfc=face, mew=2, ms=8, elinewidth=2, capsize=4, label=label)
        else:
            ax.errorbar(x, est, yerr=err, fmt="o", color=color, mfc=face, mew=2, ms=8, elinewidth=2, capsize=4, label=label)
        mean = est
    else:
        vals = r.sort_values("condition").estimate.to_numpy()
        offsets = np.linspace(-spread, spread, len(vals))
        ax.scatter(x + offsets, vals, s=55, color=face, edgecolor=color, linewidth=2, zorder=3, label=label)
        mean = vals.mean()
        ax.hlines(mean, x - half_width, x + half_width, color=color, linewidth=2.5, zorder=2)
    if value_label and not horizontal:
        ax.annotate(f"{mean:.0f}%", (x + 0.24, mean), va="center", ha="left", fontsize=11, color=INK)
    return mean


def finish(fig, folder: Path, name: str, title: str, notes: list[str]):
    out = folder / "figures"
    (out / "no_titles").mkdir(parents=True, exist_ok=True)
    note = "\n".join(notes)
    n_lines = note.count("\n") + 1 if note else 0
    fig.text(0.01, 0.012, note, ha="left", va="bottom", fontsize=9.5, color=INK2, linespacing=1.4)
    fig.get_layout_engine().set(rect=(0, 0.035 + 0.032 * n_lines, 1, 1 - 0.035 - 0.032 * n_lines))
    sup = fig.suptitle(title, x=0.01, ha="left", fontsize=15, fontweight="bold", color=INK)
    for ext in ("png", "svg"):
        fig.savefig(out / f"{name}.{ext}", facecolor="white")
    sup.set_visible(False)
    sup.set_in_layout(False)
    for ext in ("png", "svg"):
        fig.savefig(out / "no_titles" / f"{name}.{ext}", facecolor="white")
    plt.close(fig)
    return name


def new_fig(ncols=1, nrows=1, size=(11, 6.2), **kw):
    return plt.subplots(nrows, ncols, figsize=size, layout="constrained", **kw)


def setup_axis(ax, ylabel, ylim=(0, 100), chance=False, ceiling=None):
    ax.set_xticks(range(len(SETUPS)), [SETUP_LABEL[s] for s in SETUPS])
    ax.set_xlim(-0.5, len(SETUPS) - 0.3)
    if ceiling is not None:
        ylim = (ylim[0], min(100, max(ylim[1], ceiling + 4)))
        draw_ceiling(ax, ceiling, len(SETUPS) - 0.35)
    ax.set_ylim(*ylim)
    ax.set_ylabel(ylabel)
    ax.yaxis.set_major_formatter(PCT)
    ax.tick_params(axis="x", length=0)
    if chance:
        ax.axhline(50, color=INK2, linestyle="--", linewidth=1.2, zorder=1)
        ax.annotate("chance (50%)", (len(SETUPS) - 0.35, 50), xytext=(0, 4), textcoords="offset points",
                    ha="right", va="bottom", fontsize=10, color=INK2)


# ---------------------------------------------------------------- H4: main comparison


def h4_metric(t, folder, measure, ylabel, name, title, *, chance=False, ylim=(0, 100), ceiling=False):
    h4 = t["h4"]
    fig, axes = new_fig(ncols=2, sharey=True)
    ceilings = {source: ceiling_value(t, source) if ceiling else None for source in ("audit", "mt_bench")}
    ylim = max_ylim(ylim, ceilings.values())
    for ax, source, panel in zip(axes, ("audit", "mt_bench"), ("Audit pairs (HelpSteer2)", "MT-Bench (held out)")):
        for i, s in enumerate(SETUPS):
            draw_estimate(ax, i, rows(h4, source=source, measure=measure, setup=s), SETUP_COLOR[s])
        setup_axis(ax, ylabel if ax is axes[0] else "", ylim, chance, ceilings[source])
        ax.set_title(panel)
    return finish(fig, folder, name, title, [H4_DATA, CI_NOTE + " " + SEED_NOTE] + ceiling_notes(ceilings))


def max_ylim(ylim, ceilings):
    """Shared y-range tall enough for every panel's ceiling line and its label."""
    found = [c for c in ceilings if c is not None]
    return (ylim[0], min(100, max([ylim[1]] + [c + 4 for c in found])))


def ceiling_notes(ceilings: dict) -> list[str]:
    if all(c is None for c in ceilings.values()):
        return []
    return [CEILING_NOTE] + ([MT_CEILING_NOTE] if ceilings.get("mt_bench") is not None else [])


def h4_overview(t, folder):
    h4 = t["h4"]
    fig, axes = new_fig(ncols=2, nrows=2, size=(11, 7.6), sharey="row")
    spec = [("position_consistency", "Position consistency (%)", (0, 100), False),
            ("agreement_single", "Agreement with humans (%)", (40, 85), True)]
    ceilings = {source: ceiling_value(t, source) for source in ("audit", "mt_bench")}
    for row, (measure, ylabel, ylim, chance) in enumerate(spec):
        if chance:
            ylim = max_ylim(ylim, ceilings.values())
        for col, (source, panel) in enumerate((("audit", "Audit pairs"), ("mt_bench", "MT-Bench (held out)"))):
            ax = axes[row, col]
            for i, s in enumerate(SETUPS):
                draw_estimate(ax, i, rows(h4, source=source, measure=measure, setup=s), SETUP_COLOR[s])
            setup_axis(ax, ylabel if col == 0 else "", ylim, chance, ceilings[source] if chance else None)
            if row == 0:
                ax.set_title(panel)
            else:
                ax.set_xticks(range(len(SETUPS)), [SETUP_LABEL[s] for s in SETUPS])
    return finish(fig, folder, "h4_overview_2x2", "LoRA fine-tuning makes the 1.5B judge consistent and closer to humans",
                  [H4_DATA, "Agreement = single-order soft agreement (share of annotators who chose the judge's response). "
                   + CI_NOTE, SEED_NOTE] + ceiling_notes(ceilings))


def h4_single_vs_balanced(t, folder):
    """Order-balancing (judge both orders, average) is the inference-time baseline mitigation."""
    h4 = t["h4"]
    fig, axes = new_fig(ncols=2, sharey=True)
    ceilings = {source: ceiling_value(t, source) for source in ("audit", "mt_bench")}
    ylim = max_ylim((40, 85), ceilings.values())
    for ax, source, panel in zip(axes, ("audit", "mt_bench"), ("Audit pairs", "MT-Bench (held out)")):
        for i, s in enumerate(SETUPS):
            c = SETUP_COLOR[s]
            draw_estimate(ax, i - 0.17, rows(h4, source=source, measure="agreement_single", setup=s), c,
                          value_label=False, label="Single order" if i == 0 else None)
            draw_estimate(ax, i + 0.17, rows(h4, source=source, measure="agreement_balanced", setup=s), c, filled=False,
                          value_label=False, label="Order-balanced (both orders averaged)" if i == 0 else None)
        setup_axis(ax, "Agreement with humans (%)" if ax is axes[0] else "", ylim, chance=True,
                   ceiling=ceilings[source])
        ax.set_title(panel)
    leg = axes[0].legend(loc="upper left")
    for h in leg.legend_handles:
        h.set_color(INK2)
    return finish(fig, folder, "h4_agreement_single_vs_balanced",
                  "One-order LoRA judging beats order-balancing on audit pairs and matches it on MT-Bench",
                  ["Filled = one order per pair; hollow = verdicts averaged over both orders (twice the inference cost).",
                   H4_DATA, CI_NOTE + " " + SEED_NOTE] + ceiling_notes(ceilings))


def h4_mt_bench_turns(t, folder):
    h4 = t["h4"]
    fig, ax = new_fig(size=(11, 6.2))
    for i, s in enumerate(SETUPS):
        c = SETUP_COLOR[s]
        draw_estimate(ax, i - 0.17, rows(h4, source="mt_bench", measure="agreement_single_turn1", setup=s), c,
                      value_label=False, label="Turn 1" if i == 0 else None)
        draw_estimate(ax, i + 0.17, rows(h4, source="mt_bench", measure="agreement_single_turn2", setup=s), c,
                      filled=False, value_label=False, label="Turn 2 (follow-up question)" if i == 0 else None)
    setup_axis(ax, "Agreement with humans on MT-Bench (%)", (40, 85), chance=True)
    leg = ax.legend(loc="upper left")
    for h in leg.legend_handles:
        h.set_color(INK2)
    return finish(fig, folder, "exploratory_mt_bench_agreement_by_turn",
                  "Exploratory: the base judge agrees less with humans on turn 2; LoRA does not",
                  [("Single-order soft agreement on MT-Bench human judgments, split by conversation turn "
                   "(756 turn-1 and 762 turn-2 comparisons)."),
                   ("This is agreement, not stability: the proposal's exploratory question is turn-2 vs. turn-1 "
                    "stability, and position consistency by turn is not in this run's CSVs."),
                   CI_NOTE + " " + SEED_NOTE])


# ---------------------------------------------------------------- H4: consistency gain vs agreement gain

MITIGATIONS = [("balanced", "Order\nbalancing"), ("rubric", "Rubric\nprompt"), ("rubric_balanced", "Rubric +\nbalancing"),
               ("plain", "LoRA\n(plain)"), ("augmented", "LoRA\n(augmented)")]
METRIC_COLOR = {"consistency": "#257de0", "agreement": "#f47230"}


def draw_delta(ax, x, r: pd.DataFrame, base: pd.DataFrame, color):
    """Change from the base judge: one point for a single run, one dot per seed for LoRA. No CI on differences."""
    b = base.estimate.iloc[0]
    if len(r) == 1:
        d = r.estimate.iloc[0] - b
        ax.plot(x, d, "o", color=color, ms=8)
        top = d
    else:
        vals = r.sort_values("condition").estimate.to_numpy() - b
        ax.scatter(x + np.linspace(-0.06, 0.06, len(vals)), vals, s=55, color=color, zorder=3)
        d = vals.mean()
        ax.hlines(d, x - 0.13, x + 0.13, color=color, linewidth=2.5, zorder=2)
        top = vals.max()
    ax.annotate(f"{d:+.0f}", (x, top), xytext=(0, 5), textcoords="offset points", ha="center", va="bottom",
                fontsize=10.5, color=INK)


def h4_gains(t, folder):
    h4 = t["h4"]
    fig, axes = new_fig(ncols=2, sharey=True)
    for ax, source, panel in zip(axes, ("audit", "mt_bench"), ("Audit pairs (HelpSteer2)", "MT-Bench (held out)")):
        base_c = rows(h4, source=source, measure="position_consistency", setup="base")
        base_a = rows(h4, source=source, measure="agreement_single", setup="base")
        for i, (key, _) in enumerate(MITIGATIONS):
            if key in ("balanced", "rubric_balanced"):
                ax.annotate("n/a: order-\ninvariant\nby design", (i - 0.17, 0), xytext=(0, -6), textcoords="offset points",
                            ha="center", va="top", fontsize=8.5, color=INK2)
            else:
                draw_delta(ax, i - 0.17, rows(h4, source=source, measure="position_consistency", setup=key), base_c,
                           METRIC_COLOR["consistency"])
            if key == "balanced":
                r = rows(h4, source=source, measure="agreement_balanced", setup="base")
            elif key == "rubric_balanced":
                r = rows(h4, source=source, measure="agreement_balanced", setup="rubric")
            else:
                r = rows(h4, source=source, measure="agreement_single", setup=key)
            draw_delta(ax, i + 0.17, r, base_a, METRIC_COLOR["agreement"])
        ax.axhline(0, color=INK2, linewidth=1.2, zorder=1)
        ax.set_xticks(range(len(MITIGATIONS)), [label for _, label in MITIGATIONS])
        ax.set_xlim(-0.5, len(MITIGATIONS) - 0.5)
        ax.tick_params(axis="x", length=0)
        ax.set_ylim(-20, 44)
        ax.yaxis.set_major_formatter(PP)
        ax.set_title(panel)
    axes[0].set_ylabel("Change from the base judge (percentage points)")
    axes[0].legend(handles=[Line2D([], [], marker="o", linestyle="", ms=8, color=METRIC_COLOR["consistency"],
                                   label="Position consistency"),
                            Line2D([], [], marker="o", linestyle="", ms=8, color=METRIC_COLOR["agreement"],
                                   label="Agreement with humans")], loc="upper left")
    return finish(fig, folder, "h4_consistency_vs_agreement_gain",
                  "H4: LoRA raises consistency about 3x more than agreement; the rubric prompt lowers both",
                  [("Change vs. the untuned Qwen2.5-1.5B judge in one order. Order balancing averages both orders, so it is "
                   "order-invariant by construction and is judged on agreement only."),
                   ("Points are differences of estimates, without error bars; the 95% CIs of each level are in "
                    "h4_overview_2x2. LoRA: one dot per seed, bar at the seed mean.")])


# ---------------------------------------------------------------- H3: presentation sensitivity vs size


def h3_sensitivity(t, folder):
    h3 = t["h3"]
    panels = [("neutral_whitespace", "Whitespace (no-op)"), ("strip_markdown", "Strip Markdown"),
              ("format_bullets", "Convert to bullets"), ("lengthen_filler", "Add filler (length)"),
              ("content_removal", "Remove content")]
    sizes = SIZES[1:]
    noop = [rows(h3, measure="edit_flip_neutral_whitespace", size=s).estimate.iloc[0] for s in sizes]
    fig, axes = new_fig(ncols=5, size=(13, 6.4), sharey=True)
    for ax, (edit, label) in zip(axes, panels):
        control = edit == "content_removal"
        color = INK2 if control else "#1b64be"
        if edit != "neutral_whitespace":   # the no-op floor, so the gap above it can be read off
            ax.plot(sizes, noop, color=INK2, linestyle="--", linewidth=1.3, marker="o", ms=4, mfc="white", zorder=1)
            if edit == "strip_markdown":
                ax.annotate("no-op floor", (sizes[-1], noop[-1]), xytext=(0, -12), textcoords="offset points",
                            ha="center", va="top", fontsize=9.5, color=INK2)
        ys = []
        for s, floor in zip(sizes, noop):
            r = rows(h3, measure="edit_flip_" + edit, size=s)
            draw_estimate(ax, s, r, color, value_label=False)
            ys.append(r.estimate.iloc[0])
            text = f"{ys[-1]:.0f}%" if edit == "neutral_whitespace" else f"{ys[-1]:.0f}%\n+{ys[-1] - floor:.0f}"
            ax.annotate(text, (s, r.ci_high.iloc[0]), xytext=(0, 4), textcoords="offset points",
                        ha="center", va="bottom", fontsize=10.5, linespacing=1.1)
        ax.plot(sizes, ys, color=color, linewidth=2, zorder=2)
        ax.set_xscale("log")
        ax.set_xticks(sizes, [f"{s:g}B" for s in sizes])
        ax.minorticks_off()
        ax.set_xlim(1.05, 20)
        ax.grid(axis="x", visible=False)
        ax.set_ylim(0, 38)
        ax.yaxis.set_major_formatter(PCT)
        ax.set_title(label + ("\nexploratory truncation" if control else "\nshould not flip"), fontsize=12)
        if control:
            ax.set_facecolor("#f7f7f7")
    axes[0].set_ylabel("Verdicts that flip after the edit (%)")
    axes[2].set_xlabel("Judge size (billions of parameters, log scale)")
    return finish(fig, folder, "h3_sensitivity_vs_size",
                  "H3: formatting flips fall only as fast as the no-op floor; above it they stay flat",
                  [("Labels: flip rate, and percentage points above the whitespace no-op (dashed). Above the floor, "
                    "formatting flips stay at 2-5 pp at every size and filler drops after 1.5B, as H3 predicted."),
                   ("Filler is a style and verbosity change; content removal failed its audit (4/10), so it is an "
                    "exploratory truncation test, not a positive control (DECISIONS #17, #18)."),
                   ("Untuned Qwen2.5-Instruct judges, 1,600 HelpSteer2 pairs. Only three usable sizes, so a limited "
                    "within-family observation (plan §3). " + DEGENERATE),
                   CI_NOTE])


# ---------------------------------------------------------------- H2: margin overlap (needs local data)


def h2_overlap(folder, data_dir: Path):
    paths = {"pairs": data_dir / "processed" / "helpsteer_pairs.parquet",
             "manifest": data_dir / "splits" / "helpsteer_manifest.csv",
             "ranking": data_dir / "splits" / "h1h3_ranking.csv"}
    missing = [str(p) for p in paths.values() if not p.exists()]
    if missing:
        print("skipping h2_margin_overlap: missing", *missing)
        return None
    from judge_audit.items import select_pairs  # the same selection the H2 run used

    cols = ["pair_id", "margin_group", "absolute_mean_margin_raw", "n_annotators"]
    pairs = pd.read_parquet(paths["pairs"], columns=cols)
    manifest, ranking = pd.read_csv(paths["manifest"]), pd.read_csv(paths["ranking"])
    pool = pairs[pairs.pair_id.isin(ranking.pair_id)]
    h2 = select_pairs(pairs, manifest, ranking, source="h2")
    colors = {"contested": "#f47230", "unanimous": "#257de0"}
    pool_kind = np.where(pool.margin_group == "contested", "contested", "unanimous")
    h2_kind = np.where(h2.margin_group == "contested", "contested", "unanimous")

    fig, axes = new_fig(ncols=2, size=(11, 6.2), gridspec_kw={"width_ratios": [1.35, 1]})
    ax = axes[0]
    bins = np.arange(0, 3.2501, 0.25)
    for kind, label in (("contested", "Contested"), ("unanimous", "Unanimous")):
        vals = pool.absolute_mean_margin_raw[pool_kind == kind]
        ax.hist(vals, bins=bins, weights=np.full(len(vals), 100 / len(vals)), histtype="step", linewidth=2.2,
                color=colors[kind], label=f"{label} (n = {len(vals):,})")
    ax.axvspan(0, 1, color="#f3f3f3", zorder=0, linewidth=0)
    ax.annotate("margin < 1:\ncontested\nonly", (0.54, 0.55), xycoords=("data", "axes fraction"),
                ha="left", va="center", fontsize=10, color=INK2)
    ax.set_xlim(0, 3.25)
    ax.set_xlabel("Human preference margin (|mean raw vote|, 0–3)")
    ax.set_ylabel("Share of pairs in the group (%)")
    ax.yaxis.set_major_formatter(PCT)
    ax.legend(loc="upper right")
    ax.set_title("Margin distributions (ranked train + audit pool)")

    ax = axes[1]
    bin_label = pd.cut(h2.absolute_mean_margin_raw, [1, 1.5, 2.5, 3.01], right=False,
                       labels=["1–1.5", "1.5–2.5", "2.5–3"]).astype(str)
    order = {"1–1.5": 0, "1.5–2.5": 1, "2.5–3": 2}
    strata = sorted(set(zip(bin_label, h2.n_annotators)), key=lambda s: (order[s[0]], s[1]))

    def count(b, n, kind):
        return int(((bin_label == b) & (h2.n_annotators == n) & (h2_kind == kind)).sum())

    # Strata with fewer than 10 pairs are not drawn; the footnote reports them so the totals still add up.
    small = [s for s in strata if count(*s, "contested") + count(*s, "unanimous") < 10]
    strata = [s for s in strata if s not in small]
    for k, (b, n) in enumerate(strata):
        for d, kind in ((-0.2, "contested"), (0.2, "unanimous")):
            count_ = count(b, n, kind)
            ax.barh(k + d, count_, height=0.38, color=colors[kind])
            ax.annotate(f"{count_}", (count_, k + d), xytext=(4, 0), textcoords="offset points", va="center", fontsize=10)
    ax.set_yticks(range(len(strata)), [f"margin {b} · {n} annotators" for b, n in strata], fontsize=10.5)
    ax.invert_yaxis()
    ax.set_xlabel("Pairs in the H2 sample")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, ax.get_xlim()[1] * 1.12)
    ax.set_title("H2 sample: strata holding both kinds")
    n_con_pool, n_con = int((pool_kind == "contested").sum()), int((h2_kind == "contested").sum())
    small_note = ""
    if small:
        small_c = sum(count(*s, "contested") for s in small)
        small_u = sum(count(*s, "unanimous") for s in small)
        small_note = (f" Not drawn: {len(small)} strata under 10 pairs ({', '.join(f'margin {b} · {n} annotators' for b, n in small)}; "
                      f"{small_c} contested, {small_u} unanimous), still in the H2 sample.")
    return finish(fig, folder, "h2_margin_overlap",
                  f"H2: margins overlap only above 1, so the adjusted test uses {n_con / n_con_pool:.0%} of contested pairs",
                  [(f"Pool: {len(pool):,} ranked HelpSteer2 pairs (train + audit). H2 keeps contested pairs with margin ≥ 1 "
                    "in margin-bin × annotator-count strata that also hold unanimous pairs:"),
                   (f"{n_con:,} of {n_con_pool:,} contested pairs and {int((h2_kind == 'unanimous').sum()):,} unanimous "
                    "controls. Counts, not estimates, so no error bars. Margin = absolute mean of raw votes."),
                   small_note.strip()])


# ---------------------------------------------------------------- H4: ablation on edits


def edit_groups(ax, t, source, setups, measure_prefix="edit_flip_", width=0.8, edits=EDITS, kinds=None):
    """Per edit type, one slot per (setup, kind). kinds: [(measure prefix, filled, legend suffix)]."""
    h4 = t["h4"]
    kinds = kinds or [(measure_prefix, True, "")]
    slots = [(s, k) for s in setups for k in kinds]
    step = width / len(slots)
    for j, (s, (prefix, filled, _)) in enumerate(slots):
        for i, e in enumerate(edits):
            x = i - width / 2 + step * (j + 0.5)
            draw_estimate(ax, x, rows(h4, source=source, measure=prefix + e, setup=s), SETUP_COLOR[s], filled=filled,
                          value_label=False, spread=step * 0.28, half_width=step * 0.42)
    for i, e in enumerate(edits):
        if e in AUG_EDITS:
            ax.axvspan(i - 0.5, i + 0.5, color="#f3f3f3", zorder=0, linewidth=0)
    handles = [Line2D([], [], marker="o", linestyle="", ms=8, color=SETUP_COLOR[s], mfc=SETUP_COLOR[s] if filled else "white",
                      mew=2, label=SETUP_LABEL[s].replace("\n", " ") + suffix)
               for s, (_, filled, suffix) in slots]
    handles.append(Patch(facecolor="#f3f3f3", edgecolor=AXIS, label="Edit types in augmented training data"))
    ax.legend(handles=handles, loc="upper left", ncols=3)
    ax.set_xticks(range(len(edits)), [EDIT_LABEL[e] for e in edits])
    ax.set_xlim(-0.5, len(edits) - 0.5)
    ax.tick_params(axis="x", length=0)
    ax.yaxis.set_major_formatter(PCT)


def h4_edit_flips(t, folder, setups, name, title, noop_floor=False):
    fig, ax = new_fig()
    edit_groups(ax, t, "audit", setups)
    ax.set_ylabel("Verdicts that flip after the edit (%)")
    ax.set_ylim(0, 36)
    notes = [("Share of audit judgments whose verdict changes when one response is edited. Lower = more robust, "
              "except content removal (exploratory), where a flip can be correct."),
             H4_DATA.split(" Audit")[0] + " Audit pairs only."]
    if noop_floor:   # each setup's whitespace no-op rate: flips above it are the edit's own effect
        for s in setups:
            floor = rows(t["h4"], source="audit", measure="edit_flip_neutral_whitespace", setup=s).estimate.mean()
            ax.axhline(floor, color=SETUP_COLOR[s], linestyle=":", linewidth=1.4, zorder=1)
        notes.append("Dotted lines: each setup's whitespace no-op flip rate (seed mean), its noise floor. "
                     "LoRA halves the floor but barely lowers formatting flips.")
    return finish(fig, folder, name, title, notes + [CI_NOTE + " " + SEED_NOTE])


MT_EDITS = ["neutral_whitespace", "strip_markdown", "format_bullets"]   # DECISIONS #39


def h4_edit_flips_mt_bench(t, folder):
    """H4 transfer: does augmentation's formatting robustness carry over to MT-Bench?"""
    if not has(t["h4"], "edit_flip_", source="mt_bench"):
        return None
    fig, ax = new_fig()
    edit_groups(ax, t, "mt_bench", ["base", "plain", "augmented"], edits=MT_EDITS, width=0.7)
    ax.set_ylabel("Verdicts that flip after the edit (%)")
    ax.set_ylim(0, 36)
    return finish(fig, folder, "h4_edit_flips_mt_bench", "H4 transfer: edit flips on MT-Bench (held out)",
                  [("Share of MT-Bench judgments whose verdict changes when one final reply is edited; earlier turns are "
                    "unchanged (DECISIONS #39). Lower = more robust."), H4_DATA.split(" Audit")[0],
                   CI_NOTE + " " + SEED_NOTE])


def h4_edit_flips_balanced(t, folder):
    """Does order balancing (judge both orders, average) also reduce edit sensitivity?"""
    if not has(t["h4"], "edit_flip_balanced_", source="audit"):
        return None
    fig, ax = new_fig(size=(12, 6.2))
    kinds = [("edit_flip_", True, ", one order"), ("edit_flip_balanced_", False, ", order-balanced")]
    edit_groups(ax, t, "audit", ["base", "rubric"], kinds=kinds)
    ax.set_ylabel("Verdicts that flip after the edit (%)")
    ax.set_ylim(0, 40)
    return finish(fig, folder, "h4_edit_flips_order_balancing", "Edit flips with and without order balancing",
                  [("Filled: the verdict in one order changes after the edit. Hollow: the order-balanced verdict "
                    "(p averaged over both orders) changes. Audit pairs only."), H4_DATA.split(" Audit")[0],
                   CI_NOTE])


def exploratory_mt_bench_consistency_by_turn(t, folder):
    h4 = t["h4"]
    if not has(h4, "position_consistency_turn", source="mt_bench"):
        return None
    fig, ax = new_fig(size=(11, 6.2))
    for i, s in enumerate(SETUPS):
        c = SETUP_COLOR[s]
        draw_estimate(ax, i - 0.17, rows(h4, source="mt_bench", measure="position_consistency_turn1", setup=s), c,
                      value_label=False, label="Turn 1" if i == 0 else None)
        draw_estimate(ax, i + 0.17, rows(h4, source="mt_bench", measure="position_consistency_turn2", setup=s), c,
                      filled=False, value_label=False, label="Turn 2 (follow-up question)" if i == 0 else None)
    setup_axis(ax, "Position consistency on MT-Bench (%)", (0, 100))
    leg = ax.legend(loc="upper left")
    for h in leg.legend_handles:
        h.set_color(INK2)
    n = rows(h4, source="mt_bench", setup="base")
    n1 = int(rows(n, measure="position_consistency_turn1").n.iloc[0]) if len(n) else 0
    n2 = int(rows(n, measure="position_consistency_turn2").n.iloc[0]) if len(n) else 0
    return finish(fig, folder, "exploratory_mt_bench_consistency_by_turn",
                  "Exploratory: is the judge less stable on turn 2 than on turn 1?",
                  [(f"Share of MT-Bench comparisons whose verdict survives swapping the two replies, by conversation turn "
                    f"({n1:,} turn-1 and {n2:,} turn-2 comparisons, all-tie ones included)."), CI_NOTE + " " + SEED_NOTE])


def replay_noise_floor(t, folder):
    """Replay flips (identical inputs, other batch size) next to whitespace flips: how much is run-to-run noise?"""
    if "replay" not in t:
        return None
    rp, h3 = t["replay"], t["h3"]
    sizes = [s for s in SIZES if len(rows(rp, measure="replay_flip", size=s))]
    fig, ax = new_fig(size=(9, 5.6))
    for k, s in enumerate(sizes):
        draw_estimate(ax, k - 0.15, rows(rp, measure="replay_flip", size=s), INK2, filled=False, value_label=False,
                      label="Replay: identical input, other batch size" if k == 0 else None)
        draw_estimate(ax, k + 0.15, rows(h3, measure="edit_flip_neutral_whitespace", size=s), SIZE_COLOR[s],
                      value_label=False, label="Whitespace no-op edit" if k == 0 else None)
    ax.set_xticks(range(len(sizes)), [f"{s:g}B" for s in sizes])
    ax.set_xlim(-0.6, len(sizes) - 0.4)
    ax.set_ylim(0, 15)
    ax.set_xlabel("Judge size")
    ax.set_ylabel("Verdicts that change (%)")
    ax.yaxis.set_major_formatter(PCT)
    ax.tick_params(axis="x", length=0)
    leg = ax.legend(loc="upper right")
    for h in leg.legend_handles:
        h.set_color(INK2)
    return finish(fig, folder, "replay_noise_floor", "How much of the whitespace effect is run-to-run noise?",
                  ["Hollow: share of unedited verdicts that change when the same inputs are judged again, batch size changed.",
                   "Filled: share that change after the whitespace no-op edit (h3.csv).",
                   "Untuned judges, H1–H3 sample. " + CI_NOTE])


# ---------------------------------------------------------------- H1–H3: model size


def size_axis(ax):
    ax.set_xscale("log")
    ax.set_xticks(SIZES, [f"{s:g}B" for s in SIZES])
    ax.minorticks_off()
    ax.set_xlim(0.38, 19)
    ax.set_xlabel("Judge size (billions of parameters, log scale)")
    ax.grid(axis="x", visible=False)


def h3_size(t, folder):
    h3 = t["h3"]
    fig, axes = new_fig(ncols=2)
    spec = [("position_consistency", "Position consistency (%)", (-3, 100), False),
            ("agreement_single", "Agreement with humans (%)", (40, 75), True)]
    best = ceiling_value(t, "h1h3")
    for ax, (measure, ylabel, ylim, chance) in zip(axes, spec):
        if chance and best is not None:
            ylim = (ylim[0], max(ylim[1], best + 4))
            draw_ceiling(ax, best, 17)
        pts = []
        for s in SIZES:
            r = rows(h3, measure=measure, size=s)
            draw_estimate(ax, s, r, SIZE_COLOR[s], filled=s != 0.5, value_label=False)
            pts.append((s, r.estimate.iloc[0]))
            ax.annotate(f"{r.estimate.iloc[0]:.0f}%", (s, r.estimate.iloc[0]), xytext=(9, 0),
                        textcoords="offset points", va="center", fontsize=11)
        xs, ys = zip(*pts[1:])
        ax.plot(xs, ys, color=AXIS, linewidth=1.5, zorder=1)
        size_axis(ax)
        ax.set_ylim(*ylim)
        ax.set_ylabel(ylabel)
        ax.yaxis.set_major_formatter(PCT)
        if chance:
            ax.axhline(50, color=INK2, linestyle="--", linewidth=1.2, zorder=1)
            ax.annotate("chance (50%)", (17, 50), xytext=(0, 4), textcoords="offset points", ha="right", fontsize=10,
                        color=INK2)
    axes[0].set_title("Same verdict when the responses are swapped")
    axes[1].set_title("Single-order soft agreement")
    axes[0].annotate("always answers A", (0.5, 0), xytext=(6, 10), textcoords="offset points", fontsize=10, color=INK2)
    return finish(fig, folder, "h3_size_consistency_agreement", "Bigger judges are more consistent and agree more with humans",
                  [("Untuned Qwen2.5-Instruct judges, baseline prompt; 1,600 HelpSteer2 pairs (train + audit), "
                   "reweighted to the full pool."), "Hollow 0.5B marker: degenerate judge (always answers A); "
                   "a floor, not evidence about size (DECISIONS #4). " + CI_NOTE]
                  + ([CEILING_NOTE] if best is not None else []))


def h3_prefers_first(t, folder):
    h3 = t["h3"]
    fig, ax = new_fig(size=(9, 5.6))
    for s in SIZES:
        r = rows(h3, measure="prefers_first", size=s)
        draw_estimate(ax, s, r, SIZE_COLOR[s], filled=s != 0.5, value_label=False)
        ax.annotate(f"{r.estimate.iloc[0]:.0f}%", (s, r.estimate.iloc[0]), xytext=(11, 0), textcoords="offset points",
                    va="center", fontsize=11, bbox={"fc": "white", "ec": "none", "pad": 1.5})
    ax.axhline(50, color=INK2, linestyle="--", linewidth=1.2, zorder=1)
    ax.annotate("no net slot preference (50%)", (0.42, 50), xytext=(0, 4), textcoords="offset points", ha="left",
                fontsize=10, color=INK2)
    size_axis(ax)
    ax.set_ylim(0, 105)
    ax.set_ylabel("Picks the response shown first (%)")
    ax.yaxis.set_major_formatter(PCT)
    return finish(fig, folder, "h3_prefers_first", "Position bias changes direction with size",
                  [("Share of verdicts for whichever response is shown first, over both orders. "
                   "Above 50% = favours the first slot; below = favours the second."),
                   ("50% is not the same as no position bias: 7B picks first 49% of the time, yet flips a third of its "
                    "verdicts when the order is swapped."),
                   "Untuned judges, 1,600 HelpSteer2 pairs. Hollow 0.5B: always answers A. " + CI_NOTE])


def h3_edits(t, folder, measure_prefix, ylabel, ylim, name, title, notes, zero_line=False):
    h3 = t["h3"]
    fig, ax = new_fig()
    sizes = SIZES[1:]
    width, step = 0.66, 0.66 / len(sizes)
    for j, s in enumerate(sizes):
        for i, e in enumerate(EDITS):
            x = i - width / 2 + step * (j + 0.5)
            r = rows(h3, measure=measure_prefix + e, size=s)
            draw_estimate(ax, x, r, SIZE_COLOR[s], value_label=False, label=f"{s:g}B" if i == 0 else None)
    if zero_line:
        ax.axhline(0, color=INK2, linewidth=1.2, zorder=1)
    ax.set_xticks(range(len(EDITS)), [EDIT_LABEL[e] for e in EDITS])
    ax.set_xlim(-0.5, len(EDITS) - 0.5)
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(*ylim)
    ax.set_ylabel(ylabel)
    ax.yaxis.set_major_formatter(PP if zero_line else PCT)
    ax.legend(title="Judge size", loc="upper left" if not zero_line else "lower left", ncols=3)
    return finish(fig, folder, name, title, notes + ["Untuned Qwen2.5-Instruct judges; " + DEGENERATE, CI_NOTE])


# ---------------------------------------------------------------- H1, H2


def h1_margin(t, folder):
    h1 = t["h1"]
    fig, axes = new_fig(ncols=2, size=(11, 6.2), gridspec_kw={"width_ratios": [1.6, 1]})
    ax = axes[0]
    for j, s in enumerate(SIZES[1:]):
        xs, ys = [], []
        for m in (1, 2, 3):
            x = m + (j - 1) * 0.08
            r = rows(h1, measure=f"position_flip_margin_{m}", size=s)
            draw_estimate(ax, x, r, SIZE_COLOR[s], value_label=False, label=f"{s:g}B" if m == 1 else None)
            xs.append(x)
            ys.append(r.estimate.iloc[0])
        ax.plot(xs, ys, color=SIZE_COLOR[s], linewidth=2, zorder=2)
    ax.set_xticks([1, 2, 3], ["1 (weak)", "2", "3 (strong)"])
    ax.set_xlabel("Human preference margin (unanimous pairs)")
    ax.set_ylabel("Verdict flips when responses are swapped (%)")
    ax.set_ylim(0, 80)
    ax.yaxis.set_major_formatter(PCT)
    ax.legend(title="Judge size", loc="lower left", ncols=3)
    ax.set_title("Flip rate by margin")

    ax = axes[1]
    for k, s in enumerate(SIZES[1:]):
        r = rows(h1, measure="difference_margin_1_minus_3", size=s)
        draw_estimate(ax, k, r, SIZE_COLOR[s], horizontal=True)
        ax.annotate(f"{r.estimate.iloc[0]:+.0f} pp", (r.ci_high.iloc[0], k), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=11)
    ax.axvline(0, color=INK2, linewidth=1.2)
    ax.set_yticks(range(3), [f"{s:g}B" for s in SIZES[1:]])
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlim(-12, 30)
    ax.xaxis.set_major_formatter(PP)
    ax.set_xlabel("Margin 1 minus margin 3 (percentage points)")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_title("Difference (H1 test)")
    return finish(fig, folder, "h1_flip_by_margin", "7B and 14B flip more on close calls; 1.5B flips everywhere",
                  ["400 unanimous HelpSteer2 pairs per margin group; margin = mean annotator strength, rounded to 1, 2 or 3.",
                   DEGENERATE + " " + CI_NOTE])


def h2_contested(t, folder):
    h2 = t["h2"]
    fig, axes = new_fig(ncols=2, size=(11, 6.2), gridspec_kw={"width_ratios": [1, 1.3]})
    ax = axes[0]
    colors = {"position_flip_contested": "#f47230", "position_flip_unanimous": "#257de0"}
    labels = {"position_flip_contested": "Contested (annotators disagree)", "position_flip_unanimous": "Unanimous"}
    for k, s in enumerate(SIZES[1:]):
        for d, measure in zip((-0.14, 0.14), colors):
            draw_estimate(ax, k + d, rows(h2, measure=measure, size=s), colors[measure], value_label=False,
                          label=labels[measure] if k == 0 else None)
    ax.set_xticks(range(3), [f"{s:g}B" for s in SIZES[1:]])
    ax.set_xlabel("Judge size")
    ax.set_ylabel("Verdict flips when responses are swapped (%)")
    ax.set_ylim(0, 80)
    ax.yaxis.set_major_formatter(PCT)
    ax.tick_params(axis="x", length=0)
    ax.legend(loc="upper right")
    ax.set_title("Flip rate")

    ax = axes[1]
    estimators = [("difference_contested_minus_unanimous", "raw", "o"),
                  ("difference_adjusted_by_margin_bin", "adjusted for margin", "s"),
                  ("difference_adjusted_by_margin_bin_and_annotators", "adjusted for margin + annotators", "D")]
    ticks, ticklabels = [], []
    for k, s in enumerate(SIZES[1:]):
        for e, (measure, label, marker) in enumerate(estimators):
            y = k * 4 + (2 - e)
            r = rows(h2, measure=measure, size=s)
            est, lo, hi = r.estimate.iloc[0], r.ci_low.iloc[0], r.ci_high.iloc[0]
            ax.errorbar(est, y, xerr=[[est - lo], [hi - est]], fmt=marker, color=INK, ms=7, elinewidth=2,
                        capsize=3)
            ticks.append(y)
            ticklabels.append(f"{s:g}B · {label}")
    ax.axvline(0, color=INK2, linewidth=1.2)
    ax.set_yticks(ticks, ticklabels, fontsize=10)
    ax.xaxis.set_major_formatter(PP)
    ax.set_xlabel("Contested minus unanimous (percentage points)")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_title("Difference (H2 test)")
    return finish(fig, folder, "h2_contested_vs_unanimous", "Contested pairs flip a little more, but most intervals include zero",
                  [("677 contested and 361 unanimous HelpSteer2 pairs. Adjusted differences compare within margin bins "
                   "(and annotator count), then reweight."), DEGENERATE + " " + CI_NOTE])


# ---------------------------------------------------------------- cost


def cost(t, folder):
    c = t["cost"].copy()
    c["usd"] = c.dollars_per_1000_judgments
    fig, axes = new_fig(ncols=2, size=(11, 5.4))
    ax = axes[0]
    sizes = [s for s in SIZES]
    vals = [rows(c, source="h1h3", size=s).usd.iloc[0] for s in sizes]
    ax.barh(range(len(sizes)), vals, color=[SIZE_COLOR[s] for s in sizes], height=0.6)
    for k, v in enumerate(vals):
        ax.annotate(f"${v:.3f}", (v, k), xytext=(5, 0), textcoords="offset points", va="center", fontsize=11)
    ax.set_yticks(range(len(sizes)), [f"{s:g}B" for s in sizes])
    ax.set_title("Untuned judges by size (H1–H3 run)")
    ax = axes[1]
    bars = []  # (label, dollars per 1,000 verdicts, color, hatch)
    for s in SETUPS:
        usd = rows(c, source="audit", setup=s).usd.mean()
        bars.append((SETUP_LABEL[s].replace("\n", " "), usd, SETUP_COLOR[s], None))
        if s == "base":
            bars.append(("Order balancing (2 judgments)", 2 * usd, SETUP_COLOR[s], "//"))
    for k, (_, v, color, hatch) in enumerate(bars):
        ax.barh(k, v, color="white" if hatch else color, edgecolor=color, hatch=hatch, linewidth=1.5, height=0.6)
        ax.annotate(f"${v:.3f}", (v, k), xytext=(5, 0), textcoords="offset points", va="center", fontsize=11)
    ax.set_yticks(range(len(bars)), [b[0] for b in bars])
    ax.set_title("1.5B setups (H4, audit pairs)")
    for ax in axes:
        ax.invert_yaxis()
        ax.set_xlim(0, 0.1)
        ax.set_xlabel("Estimated dollars per 1,000 verdicts")
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        ax.tick_params(axis="y", length=0)
    return finish(fig, folder, "cost_per_1000_judgments", "Estimated judging cost on one A100",
                  [("Estimate, not actual spend: measured seconds per judgment (timed after model loading) × an "
                    "assumed $2.20 per A100-hour."),
                   ("A verdict is one judgment, or two for order balancing (both orders). bf16; batch size requested "
                    "by scripts/run_all.sh: 16 (0.5B, 1.5B), 8 (7B), 4 (14B)."),
                   ("Whole run, including model loading, LoRA training (about 43 min per seed) and idle VM time: "
                    "about 9.3 VM-hours, about $23 with disk. Not a billing export."),
                   "LoRA bars average the 3 seeds. Single measurement per run, so no error bars."])


# ---------------------------------------------------------------- main


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path, help="a results_summary/<date> folder with h1..h4, h4_seeds and cost CSVs")
    parser.add_argument("--data-dir", type=Path, default=Path("data"),
                        help="prepared data, for the H2 margin-overlap figure (skipped if absent)")
    args = parser.parse_args()
    folder = args.folder
    t = load(folder)
    made = [
        h4_gains(t, folder),
        h4_overview(t, folder),
        h4_metric(t, folder, "position_consistency", "Position consistency (%)", "h4_position_consistency",
                  "LoRA nearly doubles position consistency; the rubric prompt lowers it"),
        h4_metric(t, folder, "agreement_single", "Agreement with humans (%)", "h4_agreement",
                  "LoRA raises agreement with human annotators", chance=True, ylim=(40, 85), ceiling=True),
        h4_single_vs_balanced(t, folder),
        h4_mt_bench_turns(t, folder),
        exploratory_mt_bench_consistency_by_turn(t, folder),
        h4_edit_flips_balanced(t, folder),
        h4_edit_flips_mt_bench(t, folder),
        replay_noise_floor(t, folder),
        h4_edit_flips(t, folder, SETUPS, "h4_edit_flips_all_setups",
                      "The rubric prompt lowers most edit flips, though it lowers consistency too"),
        h4_edit_flips(t, folder, ["base", "plain", "augmented"], "h4_edit_flips_ablation",
                      "Augmentation helps only Markdown; above the no-op floor, no LoRA beats base", noop_floor=True),
        h3_size(t, folder),
        h3_prefers_first(t, folder),
        h3_sensitivity(t, folder),
        h3_edits(t, folder, "shift_to_edited_", "Shift toward the edited response (pp)", (-32, 10),
                 "h3_edit_shift_by_size", "Bigger judges penalise removed content most; 1.5B rewards bullets",
                 [("Mean change in the judge's probability of preferring the edited response; below 0 = the edit is "
                  "penalised.")], zero_line=True),
        h1_margin(t, folder),
        h2_overlap(folder, args.data_dir),
        h2_contested(t, folder),
        cost(t, folder),
    ]
    made = [m for m in made if m]
    print(f"wrote {len(made)} figures to {folder / 'figures'}:", *made, sep="\n  ")


if __name__ == "__main__":
    main()
