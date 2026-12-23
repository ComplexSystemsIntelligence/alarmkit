# 4 Nuisance alarms: chattering, fleeting and standing

> Nuisance alarms distort every statistic and every model computed from an alarm log, so they are removed first.

Source: https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html

## Chapter 4
Nuisance alarms: chattering, fleeting and standing

Nuisance alarms distort every statistic and every model computed from an alarm log, so they are removed first. This chapter quantifies chattering with the chatter index, removes chattering annunciations with the run-length based filter of the thesis, and replays delay-timers and duration limits on the recorded log to see what they would have removed before anything is changed in the control system.

| Lifecycle stage | Monitoring and assessment (H) finds them, detailed design (D) removes them, maintenance (G) handles alarms that stand because equipment is out of service |
|---|---|
| The standards ask | No chattering or fleeting alarms; fewer than five stale alarms; deadbands and delays chosen by signal type; shelving controlled and time-limited |
| Question | Which annunciations carry no information for the operator, why are they raised, and which remedy removes them at the least cost in detection delay? |
| Input | Alarm log with activation and return-to-normal times |
| Result | Chatter index and run-length limit of every alarm; a cleaned log; the predicted effect of delay-timers |

### 4.1 Where nuisance alarms come from

A nuisance alarm is an alarm that annunciates excessively, unnecessarily, or does not return to normal after the correct response was taken [[5]]. The definition covers three behaviours with three different mechanisms. A chattering alarm goes in and out of alarm many times in a short period. It arises when a variable stays near its limit and something moves it back and forth across it: measurement noise, a control loop that oscillates, the on–off cycle of a pump. A fleeting alarm activates and clears once, within seconds; the cause is a spike, such as a pressure surge when a valve opens. A standing or stale alarm stays active for hours or days, because its limit lies inside the normal operating range of some operating mode, or because the equipment it watches is out of service.

All three are failures of design, and none says anything about the state of the plant. They matter for two reasons. For the operator, every such annunciation is an interruption that trains the habit of ignoring alarms. For the analyst, they are the largest source of error in everything that follows: a chattering alarm is correlated with every other alarm that happens to be active while it chatters, it fills the frequent patterns, and it pushes the alarm rate over the flood threshold. For this reason the cleaning of this chapter precedes every other analysis of the book.

### 4.2 Run lengths and the chatter index

A chattering alarm activates and returns to normal repeatedly within a short time, usually because a noisy or oscillating variable sits at the limit. ISA-18.2 calls an alarm chattering when it activates three or more times in a minute [[5]]; Hollifield and Habibi estimate that chattering alarms make up a large share of all annunciations in plants that have never been rationalised [[7]]. They violate the basic rule that every alarm should require a response: no operator can respond to an alarm that clears in seconds and returns in seconds.

The chatter index of Kondaveeti et al. [[31], [32]] quantifies chattering from the run lengths of an alarm, the times r between two consecutive activations of the same state. With nr the number of run lengths of r seconds, the run-length distribution normalised to a probability function, and every run length weighted by its frequency 1∕r,

| ψ=∑rPr1r,Pr=nr∑r′nr′. | (4.1) |
|---|---|

Short run lengths dominate the sum, so ψ is large exactly when the alarm returns quickly. The ISA-18.2 definition gives the cut-off ψ=3∕60=0.05 alarms per second. Because a malfunction lasts a finite time, the thesis ignores run lengths longer than a horizon τ (1200 s for the delayed-coker plant); the result is the modified index ψτ [[22]].

A small example shows how the index behaves. Suppose an alarm activates at 0, 10, 20 and 30 seconds and once more at 330 seconds. Its run lengths are 10, 10, 10 and 300 seconds, so P10=0.75 and P300=0.25, and

| ψ=0.7510+0.25300=0.075+0.0008=0.076. |
|---|

The three short run lengths contribute almost everything, the long one almost nothing. The index can be read as the mean activation frequency of the alarm while it is repeating: 0.076 activations per second is four and a half per minute, above the three per minute of the standard. An alarm that returned every 300 seconds would have ψ=0.003, and one that returned every 20 seconds exactly the cut-off.

```
ci = ak.kpi.chatter_index(log, tau=1200)
print(ci.head(5).round(4))
print(ak.kpi.chattering_alarms(log, tau=1200).head(3).round(4).to_string(index=False))

```

Example 03_nuisance/plot_01_chatter_index:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_01_chatter_index.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/03_nuisance/plot_01_chatter_index.ipynb)

In the benchmark plant one alarm chatters by both definitions: the motor current of the compressor, which oscillates around its limit during surges. Its modified index is 0.072, against 0.026 for the next alarm, and in more than eleven thousand one-minute windows it activated three or more times. Figure [4.1] compares its run-length distribution with that of a healthy alarm.

![Figure 4.1](https://complexsystemsintelligence.github.io/alarmkit/book/figures/03_nuisance/plot_01_chatter_index_1.png)

Figure 4.1. Run-length distributions of the chattering compressor motor-current alarm (left) and of the separator level alarm (right), with their chatter indices.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/03_nuisance/plot_01_chatter_index.ipynb)[Example `plot_01_chatter_index.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_01_chatter_index.html)

The chatter index depends on the sampling of the alarm logic. With a five-second scan, the shortest possible run length is ten seconds, which caps the index at 0.1; an alarm can chatter in the ISA-18.2 sense and still have an index below 0.05. The function chattering_alarms therefore reports both criteria.

### 4.3 Run-length based cleaning

Removing a chattering alarm from the analysis would remove its informative annunciations too. The thesis instead removes the annunciations that make the alarm chatter (app. 9.3 of [[1]]). The probabilities Pr∕r are summed from the longest run length downwards; the run length r∗ at which the sum reaches the cut-off splits the distribution into an informative part and a chattering part, and the first activation of every pair of activations closer than r∗ is dropped. Each alarm gets its own limit, chosen from its own data. ChatterFilter learns the limits in fit and applies them in transform; with method="merge" it instead merges activations that follow each other within a fixed gap, the effect of an off-delay timer.

In the small example above, the contribution of the longest run length, 0.25∕300=0.0008, is below the cut-off, and adding the next one, 0.75∕10, exceeds it. The limit is therefore r∗=300 seconds: the activations at 0, 10 and 20 seconds, each followed by another one within the limit, are dropped, and those at 30 and 330 seconds remain. One activation survives from the burst, the last one, so the information that the alarm was active in that period is kept, and its chatter is not. Algorithm [4.1] states the procedure.

![Algorithm\special {t4ht^+}](https://complexsystemsintelligence.github.io/alarmkit/book/main_web2x.svg)

ChatterFilter(method="runlength", tau=1200, cutoff=0.05, min_count=10, merge_gap=60)

tau: horizon of the modified index in seconds; set it to the longest time in which two activations can belong to the same malfunction. cutoff: the chatter index above which an alarm is treated; 0.05 is the three activations per minute of ISA-18.2, and a lower value cleans more aggressively. min_count: alarms with fewer activations are left alone, because their run-length distribution is not reliable. method="merge" with merge_gap joins activations closer than the gap into one annunciation instead. After fit, thresholds_ holds the limit r∗ of every treated alarm; it should be inspected, since a limit of many minutes means that the alarm does not chatter but repeats, which is a different problem.

```
cf = ak.ChatterFilter(tau=1200, cutoff=0.05).fit(log)
clean = cf.transform(log)
print("run-length limits:", {k: round(v, 1) for k, v in cf.thresholds_.items()})
print("K.I.HI activations:", len(log.filter(alarms=["K.I.HI"])), "->", len(clean.filter(alarms=["K.I.HI"])))
ci_after = ak.kpi.chatter_index(clean, tau=1200)
print("chatter index after:", round(ci_after["K.I.HI"], 4))

```

Example 03_nuisance/plot_01_chatter_index:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_01_chatter_index.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/03_nuisance/plot_01_chatter_index.ipynb)

The filter finds a limit of 15 seconds for the motor-current alarm and removes 61 percent of its activations, which brings its index down to 0.019 (fig. [4.2]). The other alarms are untouched.

![Figure 4.2](https://complexsystemsintelligence.github.io/alarmkit/book/figures/03_nuisance/plot_01_chatter_index_2.png)

Figure 4.2. Modified chatter indices of the worst alarms before and after the run-length based cleaning, with the cut-off of three alarms per minute.

### 4.4 Delay-timers and what they would have done

The classic remedies of nuisance alarms are configured in the control system. A deadband requires the variable to return beyond the limit by a margin before the alarm clears; an on-delay requires the condition to persist for some time before the alarm is raised; an off-delay requires the variable to stay normal for some time before the alarm clears [[27]]. Each of them acts on a different cause. The deadband answers noise around the limit and adds no delay to the activation, only to the clearing. The on-delay answers spikes and fleeting alarms and delays every activation by its length. The off-delay answers chattering by holding the alarm through its short returns to normal; it adds no delay to the detection, but the alarm stays on the list longer. EEMUA 191 and ISA-18.2 recommend starting values by signal type, with deadbands of a few percent of the range and delays from about fifteen seconds for flow and pressure to a minute for level and temperature [[2], [5]]; chapter [5](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#designing-informative-alarms) quantifies the trade-off between nuisance and delay for a given signal. Before changing anything in a running plant, an engineer wants to know what a delay-timer would have done to the recorded history. DelayTimerFilter replays on- and off-delays on a log without process data: annunciations shorter than the on-delay disappear, the others start later; annunciations that return within the off-delay merge with the previous one. The function delay_what_if tabulates the effect for a grid of settings.

DelayTimerFilter(on_delay=0, off_delay=0, alarms=None)

on_delay: seconds an alarm condition must persist; shorter annunciations are removed, longer ones start later. off_delay: seconds the condition must be absent; annunciations that return sooner are merged. alarms: restrict the timers to some alarms, as a real configuration would. The replay works on the recorded intervals and therefore cannot know about excursions that the existing timers already hid; it gives the additional effect of a setting.

```
top = ak.kpi.top_bad_actors(log, 6)["alarm"].tolist()
wi = ak.rationalization.delay_what_if(log, alarms=top, on_delays=(0, 10, 30, 60), off_delays=(0, 30, 120))
best = wi[(wi.on_delay == 10) & (wi.off_delay == 120)].set_index("alarm")["reduction"]
print(best.round(2))

```

Example 03_nuisance/plot_02_delays_and_durations:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_02_delays_and_durations.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/03_nuisance/plot_02_delays_and_durations.ipynb)

A ten-second on-delay with a two-minute off-delay would have removed 92 percent of the annunciations of the chattering alarm and about two fifths of those of the feed-flow alarms, at the price of ten seconds of delay (fig. [4.3]).

![Figure 4.3](https://complexsystemsintelligence.github.io/alarmkit/book/figures/03_nuisance/plot_02_delays_and_durations_1.png)

Figure 4.3. Share of the annunciations of the six worst alarms that on- and off-delay timers would have removed from the recorded log.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/03_nuisance/plot_02_delays_and_durations.ipynb)[Example `plot_02_delays_and_durations.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_02_delays_and_durations.html)

The table is read row by row, and the rows differ in kind. For the motor-current alarm a ten-second on-delay alone removes 97 percent of the annunciations and a thirty-second off-delay alone 74 percent: its annunciations are short and follow each other quickly, the two marks of chattering, and either timer cures it. The flow and temperature alarms behave differently. A ten-second on-delay removes none of their annunciations, so they are not spikes; a two-minute off-delay merges a third to two fifths of them, so many repeat within minutes; and only an on-delay of a full minute would remove nearly all, which shows that they typically last less than a minute. A minute of delay on a flow alarm is a high price, and it would treat a symptom. These alarms are raised because the limit does not fit the operating modes of the plant, and the remedy is in section [5.3](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#multivariate-and-statebased-alarms).

### 4.5 Fleeting and standing alarms

The duration of an annunciation says a lot about its value. An alarm that clears in a few seconds is unlikely to be actionable; Buddaraju estimated the reaction time of control-room operators at about twenty seconds, and the thesis removed annunciations shorter than ten seconds before mining. An alarm that stands for hours is either a long-lasting problem or, much more often, a bad limit that the operators have learned to ignore or shelve; the thesis removed annunciations longer than two hours [[22]]. In the benchmark plant almost half of the annunciations are shorter than ten seconds, and the decanter temperature alarm stood for four, five and eight days. DurationFilter removes both kinds. The distribution of the durations before and after the filter is shown in fig. [4.4].

```
print(ak.kpi.duration_statistics(log).round(3))
print(ak.kpi.stale_alarms(log, "24h").head(3))

```

Example 03_nuisance/plot_02_delays_and_durations:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_02_delays_and_durations.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/03_nuisance/plot_02_delays_and_durations.ipynb)

```
clean = ak.DurationFilter(min_duration=10, max_duration="2h").fit_transform(log)
print(len(log.alarms_only()), "->", len(clean.alarms_only()), "annunciations")

```

Example 03_nuisance/plot_02_delays_and_durations:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_02_delays_and_durations.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/03_nuisance/plot_02_delays_and_durations.ipynb)

![Figure 4.4](https://complexsystemsintelligence.github.io/alarmkit/book/figures/03_nuisance/plot_02_delays_and_durations_2.png)

Figure 4.4. Distribution of annunciation durations in the recorded log and after the duration filter.

The filters are log transformers and compose into a pipeline, which is the usual first step of every analysis in the following chapters:

```
from sklearn.pipeline import make_pipeline
clean = make_pipeline(ak.ChatterFilter(), ak.DurationFilter(), ak.TraceSegmenter("60s")).fit_transform(log)
```

### 4.6 Choosing the remedy

The remedies of this chapter fall into two groups that must not be confused. Filters applied to the log clean the data for analysis and change nothing in the plant; they are always safe. Deadbands, delays and limits change what the operator sees and go through the management of change. The filters are also the way to find out which change is worth proposing (table [4.1]).

The order of the diagnosis follows the mechanisms. An alarm with a chatter index above the cut-off and a run-length limit of seconds chatters, and needs a deadband or an off-delay. An alarm whose annunciations are mostly shorter than the reaction time of an operator is fleeting, and needs an on-delay or a filter on the signal. An alarm that the timers cannot reduce, or that stands for days, has a limit in the wrong place, and no timer will repair it.

Table 4.1. The remedies of nuisance alarms: what each acts on, what it costs, and when to choose it.

| Remedy | Removes | Cost | Choose when |
|---|---|---|---|
| ChatterFilter (run length) | repeated activations within a learned limit | none; acts on the log | preparing any analysis; finding which alarms chatter and how fast |
| DurationFilter | annunciations shorter or longer than limits | none; acts on the log | preparing sequence mining and flood analysis |
| DelayTimerFilter, delay_what_if | what a timer would remove | none; a prediction | before proposing a timer |
| Deadband | chatter from noise at the limit | delayed clearing | noisy signal, limit otherwise correct |
| On-delay | spikes, fleeting alarms | detection delay equal to the timer | the process allows the delay |
| Off-delay | chatter from oscillation | alarm stays longer on the list | repetitions within seconds to minutes |
| New or mode-dependent limit | standing alarms, alarms that follow the operating mode | engineering review | timers do not help |

In a nutshell: Nuisance alarms

- The chatter index weights the run-length distribution of an alarm by the inverse run lengths; ISA-18.2 gives the cut-off 0.05 alarms per second. Report the ISA count as well, because the scan time caps the index.
- The run-length based filter keeps the informative annunciations of a chattering alarm and removes the chattering ones, with a limit learned from each alarm’s own data.
- Replaying delay-timers on the recorded log shows what they would remove before the configuration is changed.
- Annunciations shorter than about ten seconds and longer than about two hours carry little information for analysis.
