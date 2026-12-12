# 2026 美赛 B 题｜利用太空电梯建设月球基地

[阅读英文论文 PDF](https://github.com/wuyl66187-dot/-/blob/codex/paper-figures/integrated/26B-Integrated.pdf) · [查看 LaTeX 源码](https://github.com/wuyl66187-dot/-/blob/codex/paper-figures/integrated/26B-Integrated.tex) · [查看复现说明](https://github.com/wuyl66187-dot/-/blob/codex/paper-figures/integrated/README-Integrated.md)

从 2050 年起，如何将 1 亿吨建材送到月面，并保障 10 万居民入住后第一年的供水？本项目比较太空电梯、地面火箭和混合运输三种方案，评估工期、成本、故障风险和环境影响。

## 分支导航

点击分支名可浏览该分支的全部文件。阅读完整成果请从论文分支开始，核对模型和数据可按题号查找。

| 分支 | 中文名称 | 主要内容 | 常用入口 |
| --- | --- | --- | --- |
| [`main`](https://github.com/wuyl66187-dot/-/tree/main) | 项目首页 | 汇总各分支用途，提供论文和分题入口。 | [中文导航](https://github.com/wuyl66187-dot/-/blob/main/README.md) |
| [`codex/paper-figures`](https://github.com/wuyl66187-dot/-/tree/codex/paper-figures) | 整合论文与第五问建议信 | 汇总五问、论文图表和复现数据。第五问建议信收录在论文中，比较方案时可重点看第 19–23 页。 | [论文](https://github.com/wuyl66187-dot/-/blob/codex/paper-figures/integrated/26B-Integrated.pdf) · [复现说明](https://github.com/wuyl66187-dot/-/blob/codex/paper-figures/integrated/README-Integrated.md) |
| [`codex/q1-baseline`](https://github.com/wuyl66187-dot/-/tree/codex/q1-baseline) | 第一问 · 运输与成本 | 比较三种运输路线的工期和成本，核算发射窗口、载荷与运力增长。 | [解答](https://github.com/wuyl66187-dot/-/blob/codex/q1-baseline/q1-solution.md) · [运输参数](https://github.com/wuyl66187-dot/-/blob/codex/q1-baseline/q1_transport_inputs.csv) · [运力核算](https://github.com/wuyl66187-dot/-/blob/codex/q1-baseline/integrated/capacity.py) |
| [`codex/q2-reliability`](https://github.com/wuyl66187-dot/-/tree/codex/q2-reliability) | 第二问 · 故障与可靠性 | 评估电梯停机、发射失败和停飞对交付时间的影响，用独立算法复核结果。 | [解答](https://github.com/wuyl66187-dot/-/blob/codex/q2-reliability/q2-solution.md) · [故障参数](https://github.com/wuyl66187-dot/-/blob/codex/q2-reliability/q2_reliability_inputs.csv) · [独立仿真](https://github.com/wuyl66187-dot/-/blob/codex/q2-reliability/integrated/renewal.cpp) |
| [`codex/q2-tether-redundancy`](https://github.com/wuyl66187-dot/-/tree/codex/q2-tether-redundancy) | 第二问扩展 · 双缆绳冗余 | 比较两条缆绳同步或独立运行时的完工时间，回放局部停飞和全机队停飞情景。 | [扩展模型](https://github.com/wuyl66187-dot/-/blob/codex/q2-tether-redundancy/q2-tether-extension.md) · [仿真源码](https://github.com/wuyl66187-dot/-/blob/codex/q2-tether-redundancy/integrated/q2_tether_extension.cpp) · [回放结果](https://github.com/wuyl66187-dot/-/blob/codex/q2-tether-redundancy/integrated/replay.csv) |
| [`codex/q3-water-supply`](https://github.com/wuyl66187-dot/-/tree/codex/q3-water-supply) | 第三问 · 首年供水 | 根据用水量、回收率和储存损耗估算补水班次，逐日检查入住后 365 天的库存。 | [解答](https://github.com/wuyl66187-dot/-/blob/codex/q3-water-supply/q3-solution.md) · [供水参数](https://github.com/wuyl66187-dot/-/blob/codex/q3-water-supply/integrated/q3_water_inputs.csv) · [库存核算](https://github.com/wuyl66187-dot/-/blob/codex/q3-water-supply/integrated/water.py) |
| [`codex/q4-environment`](https://github.com/wuyl66187-dot/-/tree/codex/q4-environment) | 第四问 · 环境影响 | 核算提升用电、推进剂供应与发射排放，检验累计碳排放和年度黑碳预算。 | [解答](https://github.com/wuyl66187-dot/-/blob/codex/q4-environment/q4-solution.md) · [环境参数](https://github.com/wuyl66187-dot/-/blob/codex/q4-environment/q4_environment_inputs.csv) · [预算核算](https://github.com/wuyl66187-dot/-/blob/codex/q4-environment/integrated/budget.py) |

## 如何对照不同版本

- **核对规划工期**时，分题中的 50 年示例按净运力计算。整合论文第 6–7 节将推进剂和一次性硬件一并计入总运力，建议信采用这一口径。80 年是有条件的参考方案。
- **复现第二问**时，先看可靠性分支的独立仿真。若要核对论文表 7，请使用双缆绳分支的原程序和回放结果。两套程序的库存与路线分配规则不同。
- **复现整篇论文**时，请使用 `codex/paper-figures` 分支下的 `integrated/` 目录，按[复现说明](https://github.com/wuyl66187-dot/-/blob/codex/paper-figures/integrated/README-Integrated.md)中的顺序运行。
