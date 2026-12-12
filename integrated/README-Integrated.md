# 26B 工程约束整合版

主文件为 26B-Integrated.pdf 和同名 tex。第 1–25 页包括摘要、正文、信和参考文献，第 26 页为 AI 使用说明。队号仍为 XXXXXXX。源文件包供内部复核，数据表含项目来源链接，不能直接作为匿名稿件上传。

## 阅读索引

* 第 2–5 节是原题净运力和分项对照。原 50 年成本及 2100 年供水示例不代表最终承诺。第 6–7 节采用总运力，最终建议信以该口径为准。
* 第 11 页表 5 的原始单路线与灵活方案保留为历史对照。第 13 页表 7 用原 C++ 程序重跑。两个算法的库存和路线分配规则不同，五天停飞门槛未获独立复现。
* 第 19–20 页用历史规模构造增长情景，以 NASA 不同研究中的参数核算质量。1924 m/s 仅作下降段对照。2600 m/s、干重 20 吨、5% 余量是待验证的设计条件。一次性硬件和全部推进剂都需要提升。未完成从锚点释放至着陆的轨迹设计。
* 第 21–23 页比较 77、80、90 年。77 年只在较轻方案通过，80 年参考方案的中位交付月为第 957 月，约有三个月余量。90 年的低增长与多重故障是两项独立测试。移交时间不含调试。假定运输过程中水货受保护，月面先储存至多一年，再运营一年。1% 是不可用水量损耗假设，不是实测漏率。吨数向上取整采购。

## 复现顺序

在解压目录运行。Python 需 NumPy 2.5.4 和 Matplotlib，C++ 使用 MinGW g++ 的 C++17，排版使用 XeLaTeX 和 Times New Roman。建议用 PowerShell 7，旧版 PowerShell 重定向可能生成 UTF-16。原始图件已附，无需重画即可排版。

    g++ -std=c++17 -O3 q2_tether_extension.cpp -o tether.exe
    .\tether.exe > paths.csv
    g++ -std=c++17 -O3 renewal.cpp -o renewal.exe
    .\renewal.exe > renewal.csv
    python summary.py
    python engineering.py
    python sensitivity.py
    python design.py
    python verify.py
    python repeat_all.py
    xelatex -no-shell-escape 26B-Integrated.tex
    xelatex -no-shell-escape 26B-Integrated.tex

原代码产生 12 组各 1000 条路径。summary.py 重建 replay.csv。独立更新过程产生 6000 条路径，依赖 C++ 标准库随机分布实现，跨平台可能有差异。verify.py 生成图 5、10，并检查水库存倒推与正推、路径数量及预算。repeat_all.py 在不覆盖原始 CSV 的情况下重算全部 39 个联合情景并逐格比对。原图 1 由 LaTeX 绘制，图 2–4 和 6–9 来自原项目。另可运行下行核对最早月份、净运力成本和月度供水。

    python -c "from check_26b import transport,water;transport();water()"

## 结果表

engineering.csv 是下降段基本情景，sensitivity.csv 是扩展情景。design.csv 的 80 行是正式参考方案，计算第二次采用种子 323，对应 repeat。其余情景名的参数见 design.py。每行 1000 条路径。方案不是对未来实测成功概率的估计。

passes 为达标次数，lowerPct 为 Wilson 双侧 95% 区间下限，meanGapMt 为含包装水和末班预留的整班等效平均缺口（百万吨），meanVariableTUSD 为截至时限的平均可变费用（万亿美元），meanGHGGt 为累计排放均值（十亿吨），meanA 和 meanG 为锚点和地面尝试数均值，medianMonthSuccess 为达标样本交付月中位数。失败方案的已付成本不能解释为完成造价。工程输入的证据与假设见正文和数据源表。
