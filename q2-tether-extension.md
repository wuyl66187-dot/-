# 3.4 Fine-Grained Tether Redundancy and Sway

We extend the reliability model in Sections 3.1–3.3 by resolving each Galactic Harbour into two parallel lifting lanes. Each lane comprises one 100,000-km tether and its dedicated apex anchor. This modelling assumption follows the problem's main description of two tethers and two anchors per Earth port. The glossary uses different wording about the connections, so we state the one-to-one assignment explicitly. All comparisons use the 600-month fixed mixed plan, with six ground launch sites and the original route targets of 26,760,250 tonnes from the elevator route and 73,239,750 tonnes from direct launch. The pooled-harbour model remains the control. [COMAP, pp. 1–3](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_B.pdf) · [Baseline transport plan](https://github.com/wuyl66187-dot/-/blob/cca2174cd41575744af7bdf67acc5f0a2a50f65d/q1-solution.md) · [Baseline reliability analysis](https://github.com/wuyl66187-dot/-/blob/90f49db4d5668ded67a5407f0ed02de733588e43/q2-solution.md)

### Tether-level capacity and anchor inventory

For harbour $h$, tether $c\in\{1,2\}$ and day $d$, let $z_{h,c,d}$ denote the operating state and $\eta(z_{h,c,d})$ the available fraction of nominal capacity. Each tether supplies half of the harbour's nominal lift. Let $\omega_{t,d}$ be the fraction of day $d$ in model month $t$. The lift bound is

$$
0\le x_{h,c,t}\le
\frac{L_h}{24}
\frac{\sum_d\omega_{t,d}\eta(z_{h,c,d})}
     {\sum_d\omega_{t,d}} .
$$

A single stopped tether leaves 50% of the harbour's nominal lifting capacity when its partner is nominal. If the other tether is in the 70% sway state, the harbour retains 35%. We use the same 365-day model year as Section 3. Lift is apportioned over twelve equal intervals, with fractional allocation at day boundaries. Launch opportunities are assigned to integer day windows within each month. Each stopped tether-day contributes the same lost lift in matched experiments.

Let $U_{h,t}=\lfloor K_h^At/12\rfloor$ be the cumulative nominal harbour launch slots and $U_{h,0}=0$. Set $U_{h,1,t}=\lfloor U_{h,t}/2\rfloor$ and $U_{h,2,t}=U_{h,t}-U_{h,1,t}$. Lane $c$ then has $U_{h,c,t}-U_{h,c,t-1}$ slots in month $t$. The two lanes retain the original monthly total, and each anchor receives 716 slots per year in the baseline. Cargo delivered to one anchor remains there until dispatched from that anchor. The variables $a_{h,c,t}$ and $b_{j,t}$ denote mass loaded on attempted launches, the superscript $\mathrm{ok}$ denotes mass on successful launches, and $m_{h,c,t}$ counts anchor attempts. The inventory and arrival equations become

$$
\begin{aligned}
I_{h,c,t}
&=I_{h,c,t-1}+x_{h,c,t-d_E}-a_{h,c,t}\ge 0,\\
0\le a_{h,c,t}&\le P_A m_{h,c,t},\\
Q_t&=\sum_{h,c}a_{h,c,t-d_A}^{\rm ok}+\sum_jb_{j,t-d_R}^{\rm ok}.
\end{aligned}
$$

The failed payload $a-a^{\rm ok}$ or $b-b^{\rm ok}$ enters $D_t^{\rm loss}$ once. We check the conservation identity in Section 3.1 with $I_t^{\rm tot}=\sum_{h,c}I_{h,c,t}$. The same cost function charges every attempted launch. Dispatch uses available stock and known closures, with the original route quotas and ground bookings fixed. Each split lane is assigned half of its harbour's elevator-route target. After the nominal shipping cutoff, unfinished quotas use subsequent available slots on the same infrastructure. We retain the one-month nominal transit lags and apply lift faults to new departures. A slowdown of climbers already in transit would require a separate update to their arrival times.

### Distinct failure processes

Motion of the climber couples to transverse tether motion through the Coriolis force. Solar radiation pressure is a potential external perturbation in orbital tether dynamics. These mechanisms motivate a reduced-speed operating state. We use a rate multiplier for dispatch capacity as a scheduling approximation. The **sway state** retains 70% of tether capacity, with 60% and 80% sensitivity cases. The **mechanical-outage state** represents temporary immobilization or maintenance of a climber on one tether. Its new-departure capacity is zero. The **nominal state** retains full capacity. [Cohen and Misra, 2009](https://doi.org/10.1016/j.actaastro.2008.10.003) · [Woo and Misra, 2010](https://doi.org/10.1016/j.actaastro.2010.04.023)

For the ordered states $(N,S,D)$, the daily transition matrix is

$$
\mathbf P=
\begin{pmatrix}
0.984 & 0.012 & 0.004\\
0.25 & 0.75 & 0\\
1/6 & 0 & 5/6
\end{pmatrix},
\qquad
\eta(N)=1,\quad \eta(S)=0.70,\quad \eta(D)=0.
$$

The chain starts nominal. Sway episodes last four days on average and short mechanical outages last six days on average. The stationary fractions are 93.28% nominal, 4.48% in sway and 2.24% out of service, giving 96.42% mean capacity before launch disruptions. The transition rates are engineering scenarios. The two tether processes either evolve independently or share the same state within a harbour, with identical marginal transition rates in both cases. Under stationarity, simultaneous mechanical outage has probability about 0.050% for independent tethers and 2.24% for synchronized tethers. The synchronized arm represents a shared-cause sensitivity case for Earth-port services or common controls.

**Rocket failures** retain the $p=0.1\%$ conditional cargo-loss probability and the 14-day post-failure suspension from Section 3.3. The cargo is lost when an actual attempt fails, and the suspension begins the next day. In the local case, it covers the affected ground site or the affected harbour's anchor flights. In the fleet-wide case, a ground-launch failure suspends the entire ground fleet and an anchor-launch failure suspends the entire anchor fleet. The two fleets have separate clocks. Overlapping suspensions are treated as a union. These scope assumptions test the consequence of shared vehicles and investigation procedures. [Q2 reliability inputs](https://github.com/wuyl66187-dot/-/blob/90f49db4d5668ded67a5407f0ed02de733588e43/q2_reliability_inputs.csv)

### Matched outage experiment

We measure first-year peak monthly shortfall as $\max_{1\le t\le12}(Q_t^0-Q_t)_+$, where $Q_t^0$ is the no-fault arrival of the corresponding topology. For the affected harbour, peak inventory is $\max_{1\le t\le12}\sum_c[I_{h,c,t-1}+x_{h,c,t-d_E}]$, observed after receiving lift cargo and before anchor dispatch. The whole-harbour outage stops both tethers for days 1–30. The matched staggered case stops tether 1 on days 1–30 and tether 2 on days 61–90. Each removes 60 tether-days, equivalent to 30 full harbour-days or 14,712 tonnes of nominal lift. In the two overlap tests, we also close the focal harbour's outbound anchor slots on days 31–60.

| Topology and first-year stress | Nominal lift lost (t) | Peak monthly shortfall (t) | Peak focal-harbour inventory (t) | Month of completion |
| --- | ---: | ---: | ---: | ---: |
| Pooled, no faults | 0 | 0 | 15,000 | 600 |
| Dual tether, no faults | 0 | 0 | 15,042 | 601 |
| Pooled, 30-day whole-harbour outage | 14,712 | 14,671 | 15,000 | 601 |
| Dual tether, synchronized 30-day outage | 14,712 | 14,629 | 15,042 | 601 |
| Dual tether, staggered failure of both lanes | 14,712 | 7,356 | 15,042 | 601 |
| Dual tether, single lane stopped for 30 days | 7,356 | 7,356 | 15,042 | 601 |
| Pooled, whole-harbour outage plus anchor closure | 14,712 | 14,875 | 15,496 | 602 |
| Dual tether, staggered outages plus anchor closure | 14,712 | 14,833 | 22,273 | 602 |

At equal lift loss and within the same dual topology, staggering the outages reduces the peak monthly gap by **49.7%**. The focal harbour's total peak inventory is essentially unchanged when only lift fails. When outbound anchor flights also stop, continuing lift can raise the focal harbour's peak stock. The largest individual anchor in the staggered overlap case holds 14,712 tonnes. Dedicated storage and transfer capacity therefore matter even when redundancy improves lift continuity. The no-fault split case arrives 125 tonnes short at month 600 and uses three more anchor flights than the pooled plan. The one-month difference is a discrete scheduling effect of the fixed lane assignments, so the experiments retain a separate dual no-fault reference.

### Paired simulation and implications

We evaluate 1,000 paired paths using the Section 3.3 evaluation identifiers 10001–11000 and its launch-stream seed. Each potential rocket slot uses the same failure mark across strategies. A split anchor window inherits its slots from the pooled harbour. A mark creates a failure only if that slot is attempted. We use independent random streams for tether states, synchronizing the two tethers within each harbour only in the shared-cause arm. Paths are followed to completion or month 3,600. All paths complete within the observation window in the tested cases. On-time rates are reported at month 600 and also at month 700 to distinguish cases that miss the original deadline. $\mathrm{CVaR}_{95\%}$ is the mean cost of the most expensive 50 paths.

| Model and fault scope | P50 / P95 (months) | By month 600 | By month 700 | Cost $\mathrm{CVaR}_{95\%}$ (trillion 2024 USD) | P95 first-year peak shortfall (t) | P95 first-year peak inventory per harbour (t) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pooled, rockets only, local grounding | 692 / 698 | 0.0% | 99.0% | 100.843906 | 64,625 | 42,208 |
| Dual, rockets only, local grounding | 692 / 698 | 0.0% | 99.0% | 100.844063 | 64,625 | 42,250 |
| Pooled, synchronized lift states and local grounding | 692 / 698 | 0.0% | 99.0% | 100.844707 | 66,647 | 37,179 |
| Dual, synchronized lift states and local grounding | 692 / 698 | 0.0% | 99.0% | 100.845639 | 66,606 | 37,221 |
| **Dual, independent lift states and local grounding** | **692 / 698** | **0.0%** | **99.0%** | **100.845627** | **65,798** | **37,004** |
| Dual, sway enabled, mechanical outages off, local grounding | 692 / 698 | 0.0% | 99.0% | 100.844564 | 65,158 | 40,043 |
| Dual, mechanical outages enabled, sway off, local grounding | 692 / 698 | 0.0% | 99.0% | 100.844528 | 65,459 | 38,567 |
| Dual, independent lift states and fleet-wide grounding | 864 / 882 | 0.0% | 0.0% | 100.844724 | 123,125 | 51,787 |
| Dual, synchronized lift states, no rocket faults | 625 / 628 | 0.0% | 100.0% | 100.786768 | 11,373 | 15,042 |
| Dual, independent lift states, no rocket faults | 626 / 629 | 0.0% | 100.0% | 100.786349 | 7,471 | 15,042 |

The 95% Wilson intervals for 0, 990 and 1,000 successes in 1,000 paths are 0–0.38%, 98.17–99.46%, and 99.62–100%, respectively. With local grounding, independent lift states reduce the P95 first-year gap by approximately 808 tonnes relative to synchronized states. The mean paired reduction is **131 tonnes** (95% paired bootstrap interval **44–220 tonnes**, 4,000 whole-path resamples). The P95 of maximum stock summed within a harbour falls from 37,221 to 37,004 tonnes, but the P95 of maximum stock at a single anchor increases from **18,683** to **19,414 tonnes**. Taking sway capacity from 60% to 80% changes the P95 first-year gap from 66,151 to 65,742 tonnes, with completion P95 still at month 698. Cost includes attempted flights and actual lift, with repair and standby contracts priced separately.

The principal reliability gain is smoother delivery. With rocket faults disabled, independent tethers reduce the P95 first-year shortfall by approximately 34%, while the completion P95 shifts one month later under the fixed per-lane quotas. With local rocket faults enabled, synchronized and independent lift yield the same finishing month on all 1,000 paired paths. Fleet-wide grounding pushes P95 from month 698 to month 882, an increase of **184 months**. Thus, qualifying ground and anchor fleets with independent failure responses can matter more for project completion than smoothing tether derating. For downstream water planning, the daily overlap of lift and launch closures and the inventory at each dedicated anchor are the relevant inputs.

---

### Reproduction notes

The companion C++17 simulator, q2_tether_extension.cpp, is supplied with the local deliverable. It implements the isolated two-lane and pooled controls and reads the Q2 probability, recovery period and stress window from the same CSV used in Section 3. The Q1 capacities, route quotas and fees are the pinned baseline values. The no-fault pooled control asserts the published month, both launch counts and transport cost. Each run checks monthly mass conservation.

~~~sh
g++ -std=c++17 -O3 q2_tether_extension.cpp -o tether-extension
./tether-extension q2_reliability_inputs.csv > tether-results.csv
~~~

In the local paper workspace, pass the path to the CSV under the data directory. The output includes the matched deterministic comparisons and one row per path per configuration. The following standard-library Python code recovers the main stochastic metrics.

~~~python
import csv
import math
from collections import defaultdict
from statistics import fmean

groups = defaultdict(list)
with open("tether-results.csv", encoding="utf-8-sig", newline="") as source:
    for row in csv.reader(source):
        if row[:1] == ["PATH"] and row[1] != "scenario":
            groups[row[1]].append(tuple(map(float, row[2:])))

def quantile(values, p):
    values = sorted(values)
    return values[math.ceil(p * len(values)) - 1]

for name, rows in groups.items():
    assert len(rows) == 1000
    finish = [r[1] or 3601 for r in rows]
    completed_costs = sorted((r[2] for r in rows if r[1]), reverse=True)
    tail = fmean(completed_costs[:50]) if len(completed_costs) == 1000 else None
    print(name, quantile(finish, .50), quantile(finish, .95),
          sum(t <= 600 for t in finish), sum(t <= 700 for t in finish),
          tail, quantile([r[3] for r in rows], .95),
          quantile([r[4] for r in rows], .95))
~~~
