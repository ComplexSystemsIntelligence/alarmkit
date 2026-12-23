# 3 Measuring alarm-system performance

> What makes a good alarm system, and how can it be measured? This chapter presents the seven categories of data-based metrics of Dörgő et al.

Source: https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html

## Chapter 3
Measuring alarm-system performance

What makes a good alarm system, and how can it be measured? This chapter presents the seven categories of data-based metrics of Dörgő et al. [[15]], computes the load-based metrics of the standards and the diagnostic metrics that point to the problematic alarms, and shows on a before–after comparison why the alarm rate alone is a poor judge of quality.

| Lifecycle stage | Monitoring and assessment (H); the targets come from the philosophy (A), the findings go to rationalisation (C) |
|---|---|
| The standards ask | Continuous monitoring of the alarm system against documented performance targets; identification of the alarms that cause the deviations; periodic assessment |
| Question | How far is the alarm system from its targets, which alarms are responsible, and did a change help? |
| Input | Alarm and event log with operator positions; optionally operator actions and the master alarm database |
| Result | Load metrics with their targets, the EEMUA performance level, the ranked list of bad actors, indicators of quality |

### 3.1 Seven questions, seven categories

The standards list many performance indicators, and plants report a selection of them in daily or monthly alarm reports. Dörgő and co-authors grouped the indicators by the question they answer [[15]]. Load-based metrics ask whether the operator is overloaded: alarm rates per operator position and time unit, peaks, the time spent in floods, the share of the most frequent alarms and the priority distribution. Diagnostic metrics ask which alarms cause the problems: the list of bad actors, chattering, fleeting and stale alarms, shelved and out-of-service alarms. Deployment metrics follow a rationalisation project: the share of alarms rationalised, documented and prioritised. Scaling metrics normalise other metrics per operator position, per tag or per time unit. Audit metrics count unauthorised changes and suppressions; ISA-18.2 moved them out of the performance monitoring in its 2016 edition, but they remain useful. Design metrics — false and missed alarm rates, detection delay — judge alarm limits and need ground truth, which is why academia uses them much more than industry. Finally the operator’s perspective asks whether the alarms are useful to the people who receive them: are they acted upon, how fast are they acknowledged, how often do the operators change the configured parameters.

The first two categories dominate industrial practice, and they share a weakness: they treat every alarm as a cost to be minimised. A load target can be met by deleting informative alarms as well as by deleting nuisance; none of the load metrics would notice. Quality — informativeness and actionability — has to be measured as well. The KPIReport class computes all seven categories for a log, and its compare method puts two periods side by side.

### 3.2 Load-based metrics

The load of an operator is counted in annunciated alarms per operator position: alarms that were shelved or suppressed did not reach the operator and are not counted. ISA-18.2 regards about one alarm per ten minutes (six per hour, 150 per day) as very likely to be acceptable and two per ten minutes as the maximum manageable; it targets less than one percent of ten-minute periods with more than ten alarms, at most ten alarms in any ten minutes, less than one percent of the time in flood, and a share of at most five percent for the ten most frequent alarms [[5]]. The thesis traces how the recommended time unit moved from ten minutes to an hour, then to a day, and back to ten minutes and an hour in 2016: an operator can perform extraordinarily for a short time, like a sprinter, but not for a whole shift [[1]]. The averages therefore have to be read together with the peaks.

The definitions behind the numbers are simple, but they must be fixed before two reports can be compared. Let nk be the number of alarms annunciated at one operator position in the k-th of K consecutive windows of length w. The average rate is n¯=1K∑knk and the peak rate maxknk. An alarm flood begins when more than ten alarms are annunciated within ten minutes and ends when the rate has fallen below five alarms in ten minutes; the share of time in flood is the total length of the floods divided by the length of the period. The share of the ten most frequent alarms is ∑i≤10c(i)∕∑ici with the counts c(1)≥c(2)≥… of the alarms. An alarm is stale when it stays active for more than twenty-four hours. Table [3.1] collects the targets.

Table 3.1. Load metrics of ISA-18.2 per operator position, what each of them reveals, and the usual first remedy when the target is missed.

| Metric | Target | A missed target points to |
|---|---|---|
| alarms per day | about 150, at most 300 | background load: nuisance alarms and limits that do not fit the operation (chapters [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing)and [5](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#designing-informative-alarms)) |
| alarms per hour | about 6, at most 12 | the same, on the scale of a shift |
| alarms per 10 minutes | about 1, at most 2 | the same, on the scale of one response |
| share of 10-minute windows with more than 10 alarms | below 1 % | floods: correlated and consequential alarms (chapters 6 to 8) |
| most alarms in 10 minutes | at most 10 | the worst flood; its analysis shows what to suppress |
| share of time in flood | below 1 % | frequent upsets or one chattering alarm that keeps the rate high |
| share of the ten most frequent alarms | 1 to 5 % | a few bad actors; the cheapest problem to fix |
| chattering and fleeting alarms | none | missing deadbands and delays (chapter [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing)) |
| stale alarms | fewer than 5 | alarms without a response, equipment out of service |
| priorities (low, medium, high) | about 80, 15, 5 % | priorities assigned without a consistent rule |

```
m = ak.kpi.load_metrics(log, by="console")          # worst operator position
print(m.round(2))
bench = ak.isa_benchmark(log, by="console")
print(bench[["metric", "value", "target", "status"]].round(2).to_string(index=False))

```

Example 02_kpi/plot_01_load_metrics:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_01_load_metrics.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/02_kpi/plot_01_load_metrics.ipynb)

The benchmark plant is far from the targets: on its busier console about 2.8 alarms are annunciated per ten minutes on average and 405 per day, the peak is 22 alarms in ten minutes, the plant spends 13 percent of its time in alarm floods and the ten most frequent alarms cause 78 percent of the load. Figure [3.1] shows a week of the alarm rate of the two consoles.

![Figure 3.1](https://complexsystemsintelligence.github.io/alarmkit/book/figures/02_kpi/plot_01_load_metrics_1.png)

Figure 3.1. Annunciated alarms per ten minutes on the two consoles of the benchmark plant during one week, with the flood threshold (dashed) and the ISA-18.2 target of one alarm per ten minutes (dotted).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/02_kpi/plot_01_load_metrics.ipynb)[Example `plot_01_load_metrics.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_01_load_metrics.html)

A single average says little: a high rate can mean an upset that the alarm system reports correctly, or a badly designed system in a quiet plant. The EEMUA guide therefore plots the average alarm rate per ten minutes against the peak and divides the plane into regions from overloaded through reactive, stable and robust to predictive [[2]]. The regions describe how the operators experience the system. In an overloaded system alarms are continuously too many and are ignored; in a reactive system the operators cope in steady operation but lose the overview in every upset; a stable system gives usable alarms in most upsets; a robust system stays useful in all of them; and in a predictive system alarms come early enough to prevent the upset. The package uses an approximation of the published chart whose boundaries can be replaced by the site’s own. Both consoles of the benchmark plant are reactive (fig. [3.2]).

```
points = {}
for c in ("C1", "C2"):
    mc = ak.kpi.load_metrics(log.filter(console=c))
    points[f"console {c}"] = (mc["avg_per_10min"], mc["peak_per_10min"])
    print(c, round(mc["avg_per_10min"], 2), int(mc["peak_per_10min"]),
          ak.kpi.eemua_level(mc["avg_per_10min"], mc["peak_per_10min"]))
plot_eemua(points)

```

Example 02_kpi/plot_01_load_metrics:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_01_load_metrics.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/02_kpi/plot_01_load_metrics.ipynb)

![Figure 3.2](https://complexsystemsintelligence.github.io/alarmkit/book/figures/02_kpi/plot_01_load_metrics_2.png)

Figure 3.2. The EEMUA 191 performance chart: average against peak alarm rate per ten minutes; the two consoles of the benchmark plant lie in the reactive region.

### 3.3 Diagnostic metrics

A few alarms usually produce most of the load. ISA-18.2 notes that ten to twenty alarms often cause twenty to eighty percent of the annunciations, and the literature reports cases where a single tag produced more than half of them [[27]]. The list of these bad actors, drawn as a Pareto chart (fig. [3.3]), is the most effective tool of everyday alarm management: every week, the top of the list is reviewed and fixed.

The ranking is a diagnosis only when it is read with the names of the alarms. A high and a low alarm of the same variable among the bad actors point to limits that do not fit the way the plant is operated; an alarm with many activations and many shelvings points to chattering; a group of alarms with similar counts points to one cause raising several alarms. Each of these readings leads to a different chapter of this book.

```
top = ak.kpi.top_bad_actors(log, 10)
print(top.round(3).to_string(index=False))
plot_pareto(log, 10)

```

Example 02_kpi/plot_02_bad_actors:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_02_bad_actors.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/02_kpi/plot_02_bad_actors.ipynb)

![Figure 3.3](https://complexsystemsintelligence.github.io/alarmkit/book/figures/02_kpi/plot_02_bad_actors_1.png)

Figure 3.3. The ten most frequent annunciated alarms of the benchmark plant (bars) and their cumulative share of the load (line).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/02_kpi/plot_02_bad_actors.ipynb)[Example `plot_02_bad_actors.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_02_bad_actors.html)

In the benchmark plant the low and high fresh-feed flow alarms lead the list: they follow every change of throughput, because their limits were set for the normal operating mode. The chattering motor-current alarm of the compressor comes third even though nearly nine tenths of its activations were shelved by the operator, and the reboiler temperature alarms follow the setpoint changes of the column. The high-density alarm plot (HDAP) of Kondaveeti et al. [[28]] adds time to the ranking: it colours, for every bad actor, the number of activations per time bin (fig. [3.4]). The plot is read by its patterns. A horizontal band that never fades is an alarm that is raised whatever happens in the plant, a nuisance alarm. A vertical stripe that crosses many rows is a period in which many alarms came together, a flood. Rows that light up in the same bins are alarms that say the same thing.

![Figure 3.4](https://complexsystemsintelligence.github.io/alarmkit/book/figures/02_kpi/plot_02_bad_actors_2.png)

Figure 3.4. High-density alarm plot of the twenty most frequent alarms of the benchmark plant in four-hour bins (logarithmic colour scale).

The priority distribution of the annunciated alarms should be roughly 80 percent low, 15 percent medium and 5 percent high, so that the priority itself carries information [[5]]. The benchmark plant is close to this target (88, 11 and 1 percent).

```
print(ak.kpi.priority_distribution(log).round(3))
plot_priority({"benchmark plant": log})

```

Example 02_kpi/plot_02_bad_actors:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_02_bad_actors.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/02_kpi/plot_02_bad_actors.ipynb)

The remaining diagnostic metrics — chattering, fleeting and stale alarms — have their own chapter (chapter [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing)).

### 3.4 The operator’s perspective

The quality of an alarm is decided by the operator who receives it. Nochur et al. described the operator, the alarm system and the process as a loop with dead times and probabilities of interaction [[29]]; Hu et al. were the first to analyse the operator actions that answer alarms [[30]]. Two simple metrics follow from the thesis. The actionability of an alarm is the share of its annunciations that are followed by an operator action within a time window τ, the reaction time of the operator; an alarm that is never answered either needs no action or is ignored. The number of parameter deviations between the master alarm database and the running configuration shows how much the operators accept the engineered settings; in the HF alkylation plant of the thesis it fell from about 1,800 a day before rationalisation to a few tens after it, the clearest sign of improvement that the data contained [[15]].

Actionability is not a benchmark across plants, because many actions — a valve turned in the field, a call to the field operator — never reach the log. On the alkylation log, 16 percent of the alarms are followed by a logged operator action within one minute, and the shares of single alarms range from 2–3 percent for the two most frequent alarms to more than 40 percent for others. Figure [3.5] sets the hourly load of the plant against the target and shows the alarms that produce it.

```
m = ak.kpi.load_metrics(alk)
print(m.round(2))
act = ak.actionability(alk, window="60s")
print("actioned within 60 s:", round(act["overall"], 3))
print(act["per_alarm"].head(8).round(2).to_string(index=False))

```

Example 02_kpi/plot_04_alkylation:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_04_alkylation.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/02_kpi/plot_04_alkylation.ipynb)

![Figure 3.5](https://complexsystemsintelligence.github.io/alarmkit/book/figures/02_kpi/plot_04_alkylation_1.png)

Figure 3.5. The alkylation plant: annunciated alarms per hour with the ISA-18.2 target of six (top) and its ten most frequent alarms (bottom).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/02_kpi/plot_04_alkylation.ipynb)[Example `plot_04_alkylation.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_04_alkylation.html)

### 3.5 Quality versus quantity

The HF alkylation unit of the thesis was rationalised in 2020. Its operators and engineers reported a clear improvement, yet the alarm load did not decrease; the number of annunciations even grew by a quarter, and the share of answered alarms rose only from 22 to 25 percent [[15]]. The improvement was real, but it was visible only in metrics that most plants do not monitor: the priority distribution, the number of parameter deviations, the share of very short alarms.

The benchmark plant reproduces the experiment under control. The same four weeks — the same faults, modes and operators — are simulated twice, once with the three nuisance alarms of the non-rationalised configuration and once with them rationalised.

```
before = ak.datasets.load_plant(days=28, nuisance=True)
after = ak.datasets.load_plant(days=28, nuisance=False)
cmp = ak.rationalization.compare_logs(before.log, after.log)
rows = ["n_annunciated", "avg_per_10min", "peak_per_10min", "pct_time_in_flood", "top10_share", "eemua_level",
        "top1_alarm", "n_chattering", "n_stale", "n_shelve_actions", "pct_alarms_in_normal_operation",
        "actionability", "median_ack_time_s"]
print(cmp[cmp["metric"].isin(rows)].round(3).to_string(index=False))

```

Example 02_kpi/plot_03_quality_vs_quantity:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_03_quality_vs_quantity.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/02_kpi/plot_03_quality_vs_quantity.ipynb)

The plant-wide annunciations fell by 11 percent, the average and peak rates barely moved, the EEMUA level stayed reactive, the top bad actor and the share of the ten most frequent alarms did not change. A plant manager who looked at these numbers would conclude that the project achieved little. Yet the chattering alarm and the seven stale annunciations disappeared, the operators no longer had to shelve anything (337 shelving actions in four weeks before), and the share of time in which the plant-wide alarm rate exceeded the flood threshold fell from 59 to 19 percent, because the chattering alarm no longer pushed the rate over it. Figure [3.6] shows the two views: on the EEMUA chart the two systems are neighbours, while the distribution of annunciation durations shows that the mass of short annunciations is gone.

![Figure 3.6](https://complexsystemsintelligence.github.io/alarmkit/book/figures/02_kpi/plot_03_quality_vs_quantity_1.png)

Figure 3.6. The same plant before and after the rationalisation of three alarms: the EEMUA chart barely changes (left), the distribution of annunciation durations does (right).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/02_kpi/plot_03_quality_vs_quantity.ipynb)[Example `plot_03_quality_vs_quantity.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_03_quality_vs_quantity.html)

The lesson of the thesis is that alarm-system performance is multi-objective. A single metric, once it becomes a target, stops being a good measure (Goodhart’s law), and a load target can be met by removing exactly the alarms that carry information. The informativeness and actionability of the alarms have to be part of every assessment, and the next chapters give the tools to measure them.

### 3.6 Choosing and reading the indicators

Which indicators belong in a regular report depends on what the log contains and on what the plant wants to decide (table [3.2]). The load metrics need only activation times and are the entry point everywhere. The diagnostic metrics need return-to-normal times as well, because chatter, fleeting and stale alarms are defined by durations. The operator’s perspective needs the actions of the operators in the log, and the design metrics need to know when the process was abnormal, which only a simulator or a carefully annotated history provides.

Three rules guard against the usual misreadings. Averages are compared with averages and peaks with peaks, never one with the other. A change is judged on indicators from at least two categories, because any single one can be improved without improving the alarm system. And every indicator is computed over a period long enough to contain the normal variety of operation; a month is the usual choice of the standards, and section [11.7](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#a-common-benchmark) shows how much even monthly figures vary.

Table 3.2. The indicator families of this chapter: the data they need, the functions that compute them, and how the result is used.

| Family | Needs | Functions | Use |
|---|---|---|---|
| Load | activation times, operator positions | load_metrics, isa_benchmark, eemua_level | state of the system against the targets; trend over months |
| Bad actors | activation times | top_bad_actors, plot_pareto, plot_hdap | weekly work list of the alarms to fix |
| Nuisance | activation and return times | chatter_index, fleeting_alarms, stale_alarms | candidates for deadbands, delays and removal |
| Priority | priorities | priority_distribution | whether priority still discriminates |
| Operator | operator actions, acknowledgements | actionability, response_times | whether alarms are answered; lower bound only |
| Design | known abnormal periods | far_mar, the design rows of KPIReport | quality of limits; research and simulation |
| All | two periods | KPIReport, compare_logs | before–after assessment of a change |

In a nutshell: Measuring alarm systems

- Load metrics answer whether the operator is overloaded; diagnostic metrics point to the alarms that cause it; deployment, scaling, audit, design and operator metrics complete the picture.
- Rates are counted per operator position, for annunciated (not shelved, not suppressed) alarms, and the averages are read together with the peaks.
- The Pareto chart of bad actors and the high-density alarm plot are the everyday tools; the EEMUA chart summarises the state of the system.
- Quality is visible in actionability, parameter deviations, durations and the absence of nuisance, often not in the alarm rate.
