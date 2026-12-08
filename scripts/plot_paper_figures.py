"""绘制 2026 MCM B 题论文的八张配图。

安装依赖  python -m pip install matplotlib
生成图片  python scripts/plot_paper_figures.py
中文字体  安装 Noto Sans SC 或使用 --font 指定支持简体中文的字体文件。

数值来自 26B.tex 和 q1-solution.md 的已报告结果，脚本可独立运行。
设计参照「论文图案」知识库的桑基图卡片，以及 O 奖图集的
2025 C 2503389 图1、2025 B 2517929 图9、2025 C 2516695 图23、
2022 B 2207864 图16。所有图形与文字均由脚本按本论文数据绘制。
"""

import argparse
from itertools import accumulate
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as DrawingPath
from matplotlib.ticker import StrMethodFormatter


INK = "#151D34"
MUTED = "#4E5B72"
GRID = "#DDE4ED"
VIOLET = "#5946C7"
PALE_VIOLET = "#EFEDFB"
TEAL = "#087D77"
PALE_TEAL = "#E8F6F2"
AMBER = "#A84D26"
PALE_AMBER = "#FCF1E9"


def configure_fonts(font_path=None, *, english_only=False):
    if font_path:
        font_manager.fontManager.addfont(font_path)
        family = font_manager.FontProperties(fname=font_path).get_name()
    elif english_only:
        family = "DejaVu Sans"
    else:
        names = {font.name for font in font_manager.fontManager.ttflist}
        candidates = ("Microsoft YaHei", "Noto Sans SC", "Noto Sans CJK SC", "PingFang SC", "SimHei")
        family = next((name for name in candidates if name in names), None)
        if family is None:
            raise SystemExit("请安装 Noto Sans SC，或通过 --font 指定简体中文字体文件。")
    matplotlib.rcParams.update({
        "font.family": [family, "DejaVu Sans"],
        "font.size": 10,
        "text.color": INK,
        "axes.labelcolor": MUTED,
        "axes.edgecolor": GRID,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.unicode_minus": False,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "grid.color": GRID,
        "grid.linewidth": 0.7,
        "legend.frameon": False,
        "pdf.fonttype": 42,
    })


def canvas(title, subtitle, bounds=(0.12, 0.19, 0.82, 0.54), height=4.4):
    fig = plt.figure(figsize=(8.5, height), facecolor="white")
    fig.add_artist(Rectangle((0.065, 0.897), 0.005, 0.053, transform=fig.transFigure,
                             color=VIOLET, linewidth=0))
    fig.text(0.082, 0.924, title, fontsize=18, fontweight="bold", va="center")
    fig.text(0.083, 0.833, subtitle, fontsize=9.6, color=MUTED, va="center")
    ax = fig.add_axes(bounds)
    ax.set_axisbelow(True)
    return fig, ax


def note(fig, text):
    fig.text(0.083, 0.052, text, color=MUTED, fontsize=8.4, va="center")


def label(ax, x, y, text, offset, color=INK, align="left", size=9.5):
    ax.annotate(text, (x, y), xytext=offset, textcoords="offset points", ha=align,
                va="center", fontsize=size, color=color, annotation_clip=False)


def ribbon(ax, x1, y1, x2, y2, width, color):
    step = (x2 - x1) * 0.45
    verts = [(x1, y1), (x1 + step, y1), (x2 - step, y2), (x2, y2),
             (x2, y2 + width), (x2 - step, y2 + width), (x1 + step, y1 + width),
             (x1, y1 + width), (x1, y1)]
    codes = [DrawingPath.MOVETO] + [DrawingPath.CURVE4] * 3 + [DrawingPath.LINETO]
    codes += [DrawingPath.CURVE4] * 3 + [DrawingPath.CLOSEPOLY]
    ax.add_patch(PathPatch(DrawingPath(verts, codes), facecolor=color, alpha=0.25, lw=0))


def transport_network():
    fig, ax = canvas("两条运输路线如何汇入月面", "50 年最低成本混合方案  ·  总到货 1 亿吨",
                     bounds=(0.083, 0.15, 0.84, 0.59))
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    elevator_mass = 26_760_250
    ground_mass = 73_239_750
    total = elevator_mass + ground_mass
    elevator_width, ground_width = (0.38 * mass / total for mass in (elevator_mass, ground_mass))
    left, middle, right = 0.025, 0.48, 0.83
    upper, lower, arrive = 0.57, 0.16, 0.29
    node_width = 0.011

    ribbon(ax, left + node_width, upper, middle, upper, elevator_width, VIOLET)
    ribbon(ax, middle + node_width, upper, right, arrive + ground_width, elevator_width, VIOLET)
    ribbon(ax, left + node_width, lower, right, arrive, ground_width, TEAL)
    for x, y, width, color in [(left, upper, elevator_width, VIOLET),
                               (middle, upper, elevator_width, VIOLET),
                               (left, lower, ground_width, TEAL),
                               (right, arrive, ground_width, TEAL),
                               (right, arrive + ground_width, elevator_width, VIOLET)]:
        ax.add_patch(Rectangle((x, y), node_width, width, fc=color, lw=0))
    for x, title, detail in [(left, "3 座银河港", "电梯路线起点"),
                              (middle, "顶点锚", "暂存与火箭换装"),
                              (right, "月面基地", "按实际到货计量")]:
        ax.text(x, 0.91, title, fontsize=12, fontweight="bold")
        ax.text(x, 0.80, detail, fontsize=9, color=MUTED)
    ax.text(left, 0.08, "6 处地面发射场", fontsize=11, fontweight="bold", color=TEAL)
    ax.text(0.24, 0.62, "电梯提升 · 1 月", color=VIOLET, ha="center", va="center")
    ax.text(0.64, 0.603, "锚点转运 · 1 月", color=VIOLET, ha="center", va="center")
    ax.text(0.36, 0.323, "地面直飞 · 1 月", color=TEAL, ha="center", va="center")
    ax.text(right + 0.029, 0.625, f"{elevator_mass / total:.2%}", color=VIOLET, fontweight="bold", va="center")
    ax.text(right + 0.029, 0.428, f"{ground_mass / total:.2%}", color=TEAL, fontweight="bold", va="center")
    note(fig, "带宽按月面实际到货量编码 · 航段时滞采用论文基准情景。")
    return fig


def cost_frontier():
    fig, ax = canvas("Minimum transport cost vs. delivery time",
                     "Baseline capacity | 179,000 t of annual lift per harbor")
    # 第一问解题稿前沿选点。横轴使用原始月数除以 12。
    months = [564, 576, 600, 660, 720, 900, 1200, 1800, 2160, 2236, 2237]
    costs = [101.897, 101.509, 100.735, 98.801, 96.867, 91.067, 81.401, 62.069, 50.470, 48.021, 48.000]
    years = [month / 12 for month in months]
    ax.set(xlim=(42, 196), ylim=(42, 126), xlabel="Delivery time (years)",
           ylabel="Minimum cost (trillion 2024 USD)")
    ax.set_xticks([50, 75, 100, 125, 150, 175])
    ax.set_yticks([50, 70, 90, 110])
    ax.grid(axis="y")
    ax.plot(years, costs, color=VIOLET, lw=2.2, marker="o", ms=3.8)
    ax.scatter(62.75, 120.005, marker="s", s=38, color=TEAL, zorder=3)
    label(ax, 62.75, 120.005, "Earliest ground-only: 120.005", (9, 0), TEAL)
    ax.scatter(years[-1], costs[-1], marker="D", s=38, color=TEAL, zorder=4)
    ax.annotate("Earliest elevator-only: 48.000", (years[-1], costs[-1]), xytext=(184, 71),
                ha="right", va="center", fontsize=9.5, color=TEAL,
                arrowprops={"arrowstyle": "->", "color": TEAL, "lw": 1,
                            "relpos": (1, 0), "shrinkB": 6})
    ax.scatter(50, 100.735, s=90, facecolor=VIOLET, edgecolor="white", linewidth=1.4, zorder=5)
    ax.annotate("50 years: 100.735", (50, 100.735), xytext=(54, 78),
                ha="left", va="center", fontsize=9.5, color=VIOLET,
                arrowprops={"arrowstyle": "->", "color": VIOLET, "lw": 1,
                            "relpos": (0, 1), "shrinkB": 6})
    label(ax, 47, 101.897, "47 yr", (-6, 12), VIOLET)
    label(ax, 60, 96.867, "60 yr", (9, 14), VIOLET)
    note(fig, "The 50-year plan costs USD 1.162 trillion less than the 47-year plan.")
    return fig


def downtime_shortfall():
    fig, ax = canvas("集中停机会放大月度到货缺口", "每组分散与集中情景的全年提升能力损失相同",
                     bounds=(0.15, 0.19, 0.79, 0.54))
    days = [6, 30, 90]
    dispersed = [532, 2410, 7314]
    concentrated = [2901, 14671, 14958]
    ax.axhspan(0.57, 1.43, color=PALE_VIOLET, lw=0)
    ax.set(xlim=(-1700, 17000), ylim=(2.55, -0.55), xlabel="最大单月到货缺口（吨）")
    ax.set_yticks(range(3), [f"停机 {d} 天" for d in days])
    ax.set_xticks([0, 4000, 8000, 12000, 16000])
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="x")
    for row, (spread, single) in enumerate(zip(dispersed, concentrated)):
        ax.hlines(row, spread, single, color="#ABB6C9", lw=2)
        label(ax, spread, row, f"{spread:,}", (-8, 0), TEAL, align="right")
        label(ax, single, row, f"{single:,}", (8, 0), VIOLET)
    ax.scatter(dispersed, range(3), color=TEAL, s=48, label="分散停机", zorder=3)
    ax.scatter(concentrated, range(3), color=VIOLET, marker="D", s=43, label="集中停机", zorder=3)
    ax.legend(loc="lower right", bbox_to_anchor=(1.01, 1.0), ncols=2)
    note(fig, "30 天情景中，两种时序均使完工延后 1 个月，集中停机的月度峰值缺口约为分散停机的 6.1 倍。")
    return fig


def recovery_threshold():
    fig, ax = canvas("The 95% target falls between 4 and 5 days",
                     "Ten-site policy | 0.1% cargo loss per attempt | 1,000 paths per case")
    days = [4, 5, 6, 14]
    rates = [100, 68.7, 0.1, 0]
    intervals = [(99.62, 100), (65.76, 71.50), (0.02, 0.56), (0, 0.38)]
    positions = range(len(days))
    ax.axvspan(-0.23, 1.23, color=PALE_VIOLET, lw=0)
    ax.axhline(95, color=AMBER, lw=1.4, ls="--")
    for position, rate, (low, high) in zip(positions, rates, intervals):
        color = TEAL if rate >= 95 else VIOLET
        ax.errorbar(position, rate, yerr=[[rate - low], [high - rate]], fmt="o",
                    markerfacecolor="white", markeredgewidth=1.25, color=color,
                    capsize=5, capthick=1.2, lw=1.5, ms=4, zorder=3)
        label(ax, position, rate, f"{rate:g}%", (0, 11), color, align="center")
        interval = f"{low:.2f}% to {high:.2f}%"
        ax.text(position, 20 if rate < 1 else rate - 18, interval, ha="center", va="center",
                fontsize=8, color=MUTED)
    label(ax, 3.27, 95, "95% target", (0, 8), AMBER, align="right")
    ax.set(xlim=(-0.43, 3.43), ylim=(-7, 114), xlabel="Local grounding duration (days)",
           ylabel="Share complete by month 600")
    ax.set_xticks(positions, days)
    ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    ax.grid(axis="y")
    note(fig, "Capped bars and printed ranges show 95% Wilson intervals.")
    return fig


def normal_water_stock():
    fig, ax = canvas("正常补给下，运营库存始终守住安全线", "50 年混合方案  ·  入住后的首个自然年")
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    # 论文给出月初入库后的库存峰值。月内按 100 吨/日连续消耗。
    peaks = [9204.55, 8831.82, 9100, 9068.18, 9136.36, 9104.55, 9172.73,
             9140.91, 9109.09, 9177.27, 9031.82, 9100]
    month_starts = [0, *accumulate(days)]
    times, stock = [0], [6022.73]
    month_ends = []
    for start, end, peak in zip(month_starts, month_starts[1:], peaks):
        remaining = peak - 100 * (end - start)
        times.extend([start, end])
        stock.extend([peak, remaining])
        month_ends.append(remaining)
    ax.axhspan(6000, 10000, color=PALE_TEAL, lw=0)
    ax.axhline(6000, color=AMBER, ls="--", lw=1.3)
    ax.axhline(10000, color=TEAL, ls="--", lw=1.1)
    ax.plot(times, stock, color=VIOLET, lw=1.7)
    ax.scatter(month_starts[1:], month_ends, s=14, color=VIOLET, zorder=3)
    label(ax, 365, 10000, "库容上限", (-3, 9), TEAL, align="right")
    label(ax, 365, 6000, "安全线", (-3, -10), AMBER, align="right")
    ax.set(xlim=(-6, 371), ylim=(5400, 10800), xlabel="运营月份", ylabel="可调用库存（吨）")
    ax.set_xticks([(a + b) / 2 for a, b in zip(month_starts, month_starts[1:])], range(1, 13))
    ax.set_yticks([6000, 8000, 10000])
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    note(fig, "月初集中补给，月内每天净耗 100 吨 · 3 月与 12 月月末库存均为 6,000 吨。")
    return fig


def interrupted_water_stock():
    fig, ax = canvas("90 天补给中断需要 15,000 吨运营库存", "每天净耗 100 吨  ·  连续 90 天无可靠到货")
    ax.axhspan(6000, 15000, color=PALE_TEAL, lw=0)
    ax.axhline(6000, color=AMBER, ls="--", lw=1.4)
    ax.axvline(90, color=GRID, ls="--", lw=1.1)
    ax.plot([0, 90], [15000, 6000], color=TEAL, lw=2.6, label="15,000 吨起始库存")
    ax.plot([0, 90], [10000, 1000], color=VIOLET, lw=2, ls="--", label="10,000 吨起始库存")
    ax.plot([0, 60, 90], [6000, 0, 0], color=AMBER, lw=1.9, ls="-.", label="6,000 吨起始库存")
    ax.scatter([90, 90, 90], [6000, 1000, 0], c=[TEAL, VIOLET, AMBER], s=26, zorder=4)
    label(ax, 90, 6000, "余 6,000 吨", (7, 8), TEAL)
    label(ax, 90, 1000, "余 1,000 吨", (7, 3), VIOLET)
    label(ax, 90, 0, "累计缺 3,000 吨", (7, -2), AMBER)
    ax.text(13, 6310, "6,000 吨安全线", color=AMBER, size=9)
    ax.set(xlim=(-2, 114), ylim=(-650, 16000), xlabel="中断持续时间（天）", ylabel="可调用库存（吨）")
    ax.set_xticks([0, 15, 30, 45, 60, 75, 90])
    ax.set_yticks([0, 3000, 6000, 9000, 12000, 15000])
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.legend(loc="upper right", fontsize=8.5)
    note(fig, "入住前交付 17,000 吨净水，其中 2,000 吨用于启动装填，15,000 吨进入运营水罐。")
    return fig


def electricity_crossover():
    fig, ax = canvas("约 71.5 g CO₂e/kWh 是两条路线的排放交点", "满载条件  ·  每吨月面到货的地球端温室气体排放")
    payload = 125
    ground_emissions = 1416.404 / payload
    transfer_emissions = 75.125 / payload
    lift_kwh_per_tonne = 150_000
    slope = lift_kwh_per_tonne / 1_000_000
    threshold = (ground_emissions - transfer_emissions) / slope
    ax.axvspan(0, threshold, color=PALE_TEAL, lw=0)
    ax.axvline(threshold, color=MUTED, ls=":", lw=1.2)
    ax.plot([0, 350], [ground_emissions, ground_emissions], color=TEAL, lw=2, ls="--")
    ax.plot([0, 350], [transfer_emissions, transfer_emissions + slope * 350], color=VIOLET, lw=2.4)
    ax.scatter(threshold, ground_emissions, color=VIOLET, ec="white", s=60, zorder=4)
    label(ax, threshold, ground_emissions, f"交点 {threshold:.1f}", (9, -13), VIOLET)
    label(ax, 347, ground_emissions, "地面直飞", (-2, 10), TEAL, align="right")
    label(ax, 347, transfer_emissions + slope * 347, "电梯提升与锚点转运", (-2, 11), VIOLET, align="right")
    ax.set(xlim=(0, 360), ylim=(0, 61), xlabel="供电碳强度（g CO₂e/kWh）",
           ylabel="单位到货排放（吨 CO₂e/吨）")
    ax.set_xticks([0, 50, 100, 150, 200, 250, 300, 350])
    ax.set_yticks(range(0, 61, 15))
    ax.grid(axis="y")
    note(fig, "交点左侧，满载电梯路线的单位温室气体排放较低。计算采用论文的基准排放因子。")
    return fig


def environmental_budget():
    fig, ax = canvas("Earliest completion under 75% emissions caps",
                     "Caps are measured against emissions from the original 50-year hybrid plan.",
                     bounds=(0.40, 0.19, 0.54, 0.54))
    labels = ["Baseline grid | cumulative GHG", "Baseline grid | annual black carbon",
              "Baseline grid | both caps", "Clean grid | both caps"]
    months = [653, 734, 943, 734]
    colors = ["#8996AB", "#8996AB", VIOLET, TEAL]
    ax.barh(range(4), months, height=0.52, color=colors)
    ax.axvline(600, color=AMBER, ls=(0, (4, 2)), lw=1.65, zorder=4)
    ax.annotate("50-year target", (600, -0.57), xytext=(8, 0), textcoords="offset points",
                va="center", color=AMBER, fontsize=9.5,
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.94, "pad": 2})
    for row, (month, color) in enumerate(zip(months, colors)):
        label(ax, month, row, f"{month}", (7, 0), color if row >= 2 else INK)
    ax.set(xlim=(0, 1050), ylim=(3.57, -0.83), xlabel="Earliest completion (months)")
    ax.set_yticks(range(4), labels)
    ax.set_xticks([0, 200, 400, 600, 800, 1000])
    ax.yaxis.set_tick_params(pad=9)
    ax.grid(axis="x")
    note(fig, "Reducing grid intensity from 350 to 50 g CO₂e/kWh saves 209 months under both caps.")
    return fig


FIGURES = (
    ("01_transport_network", transport_network),
    ("02_cost_frontier", cost_frontier),
    ("03_downtime_shortfall", downtime_shortfall),
    ("04_recovery_threshold", recovery_threshold),
    ("05_normal_water_stock", normal_water_stock),
    ("06_interrupted_water_stock", interrupted_water_stock),
    ("07_electricity_crossover", electricity_crossover),
    ("08_environmental_budget", environmental_budget),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parents[1] / "output" / "figures")
    parser.add_argument("--font", type=Path, help="支持简体中文的字体文件路径")
    parser.add_argument("--revised-only", action="store_true", help="Export revised English Figures 2, 4 and 8")
    args = parser.parse_args()
    configure_fonts(args.font, english_only=args.revised_only)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    figures = [pair for pair in FIGURES if pair[0][:2] in {"02", "04", "08"}] if args.revised_only else FIGURES
    for stem, plot in figures:
        fig = plot()
        fig.savefig(args.out_dir / f"{stem}.png", dpi=300)
        fig.savefig(args.out_dir / f"{stem}.pdf", dpi=300, metadata={"CreationDate": None})
        plt.close(fig)
    print(f"Wrote {len(figures)} figures in PNG and PDF to {args.out_dir}")


if __name__ == "__main__":
    main()
