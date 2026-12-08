"""Render supplemental Figures A-C and export the paired Monte Carlo paths."""

import argparse
from pathlib import Path

import numpy as np
from plot_paper_figures import (AMBER, GRID, INK, MUTED, PALE_AMBER, PALE_TEAL,
                                PALE_VIOLET, TEAL, VIOLET, canvas, configure_fonts, plt)
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.ticker import MaxNLocator, PercentFormatter

from figure_scenarios import (GROUNDING_DAYS, LOSS_PROBABILITY, SAMPLE_SIZE, emission_limits,
                              simulate_grounding, write_paths)


OUT = Path(__file__).resolve().parents[1] / "output" / "figure_revision"


def arrow(ax, start, end, color=MUTED):
    ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "-|>", "color": color,
                                                     "lw": 1.35, "shrinkA": 0, "shrinkB": 0})


def card(ax, xy, width, height, color):
    ax.add_patch(FancyBboxPatch(xy, width, height, boxstyle="round,pad=0,rounding_size=.013",
                                linewidth=0, facecolor=color))


def topology():
    fig, ax = canvas("Two routes, one mass ledger",
                     "26.76 Mt via the elevator route and 73.24 Mt via direct rockets in the 50-year hybrid",
                     bounds=(.084, .095, .84, .68), height=5.45)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    ax.text(.02, .977, "3 Earth ports", weight="bold", va="top", color=VIOLET)
    ax.text(.255, .977, "2 tethers + 2 anchors per harbor", weight="bold", va="top", color=VIOLET)
    for index, y in enumerate((.85, .755, .66), 1):
        ax.text(.02, y, f"Port {index}", va="center", size=9.4)
        ax.scatter(.149, y, s=35, color=VIOLET, edgecolor="white", linewidth=.65, zorder=4)
        for branch, offset in (("A", .023), ("B", -.023)):
            ax.plot([.149, .218, .376], [y, y + offset, y + offset], color=VIOLET, lw=1.2)
            ax.scatter(.38, y + offset, color=VIOLET, marker="D", s=17, zorder=4)
            ax.text(.413, y + offset, f"{index}{branch}", size=8.2,
                    va="center", ha="center", color=VIOLET)
            ax.plot([.438, .492, .52], [y + offset, y + offset, y], color=VIOLET, lw=.9)
        ax.plot([.52, .57], [y, .755], color=VIOLET, lw=1.15)
    arrow(ax, (.57, .755), (.785, .755), VIOLET)
    ax.text(.58, .786, "Apex rockets", va="bottom", color=VIOLET, size=9.1)

    card(ax, (.017, .474), .34, .117, PALE_TEAL)
    ax.text(.035, .555, "10 candidate launch sites", va="center", color=TEAL, weight="bold")
    for y in (.498, .524):
        ax.scatter(np.linspace(.058, .168, 5), [y] * 5, s=10, color=TEAL)
    ax.text(.194, .511, "Direct route", size=8.7, va="center", color=TEAL)
    arrow(ax, (.357, .535), (.785, .535), TEAL)
    ax.text(.46, .565, "Earth-to-Moon rockets", va="bottom", color=TEAL, size=9.1)

    card(ax, (.785, .474), .212, .42, INK)
    ax.text(.89, .79, "Lunar colony", color="white", ha="center", weight="bold", size=10)
    ax.text(.89, .66, "100 Mt", color="white", ha="center", weight="bold", size=16)
    ax.text(.89, .565, "+ first-year water", color="white", ha="center", size=8.4)
    arrow(ax, (.89, .474), (.89, .405))

    card(ax, (.017, .265), .98, .135, INK)
    ax.text(.04, .352, "SHARED MONTHLY MASS LEDGER", color="white", size=9.8, weight="bold", va="center")
    ax.text(.04, .302, "Cumulative dispatches = anchor stock + in transit + lunar arrivals + losses",
            color="white", size=9.1, va="center")
    for index, (title, detail) in enumerate((
        ("Cost & schedule", "Lift, flights, site fees"), ("Reliability", "Grounding & replacement"),
        ("Water inventory", "Arrivals, use, reserves"), ("Emissions", "Lift energy & attempts"),
    )):
        start = .017 + .248 * index
        card(ax, (start, .025), .236, .142, "#F2F5F9")
        arrow(ax, (start + .118, .265), (start + .118, .17))
        ax.text(start + .025, .123, title, size=9.3, weight="bold", va="center")
        ax.text(start + .025, .064, detail, size=7.8, color=MUTED, va="center")
    return fig


def risk_distributions(months, costs):
    fig, placeholder = canvas("Grounding scope shifts completion and cost",
                              f"{SAMPLE_SIZE:,} paired paths per policy | {LOSS_PROBABILITY:.1%} cargo loss per attempt"
                              f" | {GROUNDING_DAYS}-day ground closures", height=6.5)
    fig.delaxes(placeholder)
    cases = (("Local grounding", TEAL), ("Common-mode grounding", VIOLET))
    m_step = 2
    month_bins = np.arange(months.min() - .5, months.max() + m_step, m_step)
    c_step = .15
    cost_bins = np.arange(costs.min() - c_step, costs.max() + 2 * c_step, c_step)
    for column, (data, bins, title, xlabel) in enumerate((
        (months, month_bins, "A  Completion time", "Month of completion"),
        (costs, cost_bins, "B  Transport cost", "Trillion constant 2024 USD"),
    )):
        left = .13 + .455 * column
        fig.text(left, .768, title, fontsize=12, weight="bold")
        peak = max(np.histogram(values, bins=bins)[0].max() for values in data) / SAMPLE_SIZE
        for row, ((case, color), values) in enumerate(zip(cases, data)):
            ax = fig.add_axes((left, .51 - .306 * row, .365, .167))
            ax.set_axisbelow(True)
            ax.grid(axis="y")
            values = np.sort(values)
            weights = np.full(SAMPLE_SIZE, 1 / SAMPLE_SIZE)
            p50, p95 = np.quantile(values, [.5, .95], method="inverted_cdf")
            ax.hist(values, bins=bins, weights=weights, color=color, alpha=.27, linewidth=0)
            if column == 1:
                tail = values[-(SAMPLE_SIZE // 20):]
                cvar = tail.mean()
                ax.hist(tail, bins=bins, weights=weights[:len(tail)], color=color, alpha=.95, linewidth=0)
                ax.axvline(cvar, color=AMBER, lw=1.5, ls=(0, (1, 2)))
                metrics = f"P50 {p50:.2f}  |  P95 {p95:.2f}  |  CVaR₉₅ {cvar:.2f}"
            else:
                metrics = f"P50 {p50:.0f} mo  |  P95 {p95:.0f} mo"
            ax.axvline(p50, color=color, lw=1.35)
            ax.axvline(p95, color=color, lw=1.5, ls=(0, (4, 2)))
            ax.set_xlim(bins[0], bins[-1])
            ax.set_ylim(0, 1.1 * peak)
            ax.xaxis.set_major_locator(MaxNLocator(5))
            ax.yaxis.set_major_locator(MaxNLocator(3))
            ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
            ax.tick_params(labelsize=8)
            fig.text(left, ax.get_position().y1 + .05, case, fontsize=9.6, color=color, weight="bold")
            fig.text(left, ax.get_position().y1 + .021, metrics, fontsize=8.45, color=MUTED)
            if row == 0:
                ax.tick_params(axis="x", labelbottom=False)
            else:
                ax.set_xlabel(xlabel, fontsize=9)
    fig.legend(handles=[Line2D([], [], lw=1.4, color=MUTED, label="P50"),
                        Line2D([], [], lw=1.4, color=MUTED, ls="--", label="P95"),
                        Line2D([], [], lw=1.5, color=AMBER, ls=":", label="CVaR₉₅"),
                        Rectangle((0, 0), 1, 1, color=MUTED, label="Highest-cost 5%")],
               loc="center left", bbox_to_anchor=(.115, .09), ncols=4, fontsize=8.5)
    fig.text(.13, .039, "Fresh stress test | Common-mode incidents close all ten ground sites. Lift and apex transfer stay operational.",
             fontsize=7.9, color=MUTED)
    return fig


def phase_diagram():
    grid_limit, nominal_bc = emission_limits(0)
    _, ramp_bc = emission_limits(4)
    fig, ax = canvas("The 50-year feasible region shrinks during ramp-up",
                     "Joint cap: 75% of baseline cumulative GHG and 75% of peak annual black carbon",
                     bounds=(.12, .2, .60, .56), height=5.25)
    ax.set(xlim=(0, 350), ylim=(0, 15), xlabel="Grid intensity, ρ (g CO₂e/kWh)",
           ylabel="Black carbon per ground flight, bᵣ (t/flight)")
    ax.set_facecolor("#F3F5F8")
    ax.add_patch(Rectangle((0, 0), grid_limit, nominal_bc, fc=PALE_VIOLET, lw=0))
    ax.add_patch(Rectangle((0, 0), grid_limit, ramp_bc, fc="#CDE8E0", lw=0))
    ax.grid(color="white", linewidth=.85)
    ax.plot([0, grid_limit, grid_limit], [nominal_bc, nominal_bc, 0], color=VIOLET, lw=2.0)
    ax.hlines(ramp_bc, 0, grid_limit, color=TEAL, lw=2.2, ls=(0, (4, 2)))
    ax.set_xticks(range(0, 351, 50))
    ax.set_yticks([0, 3, 6, 9, 12, 15])
    ax.text(14, 11.55, "Infeasible under both ramps", color=MUTED, size=9.2)
    ax.text(14, 4.5, "Feasible under\nboth ramps", color=TEAL, size=10, weight="bold", linespacing=1.4)
    for x, y, color, marker in ((350, 13.15, AMBER, "X"), (200, 9.8, INK, "o")):
        ax.scatter(x, y, c=color, marker=marker, s=57, ec="white", linewidth=.8, clip_on=False, zorder=6)
    ax.annotate("Baseline (350, 13.15)", (350, 13.15), (338, 14.15), ha="right", va="center",
                fontsize=8.4, color=AMBER, arrowprops={"arrowstyle": "-", "color": AMBER, "lw": .9})
    ax.annotate("Clean (200, 9.8)", (200, 9.8), (225, 8.3), va="center", fontsize=9,
                arrowprops={"arrowstyle": "-", "color": INK, "lw": .9})

    panel = fig.add_axes((.754, .2, .217, .56))
    panel.set(xlim=(0, 1), ylim=(0, 1))
    panel.axis("off")
    for ypos, color, tint, style, threshold, label in (
        (.83, VIOLET, PALE_VIOLET, "-", nominal_bc, "No ramp"),
        (.56, TEAL, "#CDE8E0", "--", ramp_bc, "4-year ramp"),
    ):
        panel.add_patch(Rectangle((.055, ypos - .008), .20, .055, fc=tint, lw=0))
        panel.plot([.057, .25], [ypos + .019, ypos + .019], color=color, ls=style, lw=1.8)
        panel.text(.308, ypos + .019, label, color=color, weight="bold", size=9.1, va="center")
        panel.text(.055, ypos - .085, f"Black carbon ≤ {threshold:.2f} t/flight", size=8.35, color=MUTED)
    panel.text(.055, .268, "Shared grid cap", color=INK, weight="bold", size=9.3)
    panel.text(.055, .176, f"ρ ≤ {grid_limit:.1f} g CO₂e/kWh", color=MUTED, size=8.35)
    panel.text(.055, .034, "Purple band: no ramp only", color=VIOLET, size=8.35)
    fig.text(.12, .064, "Deterministic screen | Fixed elevator manifest, 125 t/ground flight, no cargo losses.",
             fontsize=8.5, color=MUTED)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=OUT)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    configure_fonts(english_only=True)
    months, costs = simulate_grounding()
    write_paths(args.out_dir / "B_grounding_paths.csv", months, costs)
    for name, fig in (("A_model_topology", topology()),
                      ("B_grounding_distributions", risk_distributions(months, costs)),
                      ("C_joint_feasibility", phase_diagram())):
        fig.savefig(args.out_dir / f"{name}.pdf", dpi=300, metadata={"CreationDate": None})
        fig.savefig(args.out_dir / f"{name}.png", dpi=300)
        plt.close(fig)


if __name__ == "__main__":
    main()
