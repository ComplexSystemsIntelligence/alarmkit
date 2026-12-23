# 7 Mining temporal patterns and suppressing predictable alarms

> Alarms are intervals, not points: they start, last and end, and the order of their starts and ends carries the physics of the malfunction.

Source: https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html

## Chapter 7
Mining temporal patterns and suppressing predictable alarms

Alarms are intervals, not points: they start, last and end, and the order of their starts and ends carries the physics of the malfunction. This chapter explains how alarm intervals are related in time, how frequent multi-temporal sequences are defined, counted and mined, and how their measures are read. It then uses the sequences to characterise faults, turns the most reliable ones into suppression rules, repeats the mining on the levels of the plant hierarchy, compresses whole alarm traces into a grammar of recurring patterns, and uses the patterns to partition the log into scenarios with readable process models.

| Lifecycle stage | Detailed design (D): advanced alarming and designed suppression; operation (F): understanding how an upset unfolds; rationalisation (C): consequential alarms |
|---|---|
| The standards ask | Consequential alarms are identified; suppression is designed, documented and tested, never improvised; the operator sees the alarm that needs the response and not its predictable consequences |
| Question | How does a malfunction unfold in time, which sequences of alarms are typical of which fault, and which alarms are so predictable from their predecessors that they tell the operator nothing new? |
| Input | Cleaned alarm log with activation and return times; optionally fault events, operator actions and the plant hierarchy |
| Result | Frequent multi-temporal sequences with support and confidence; fault signatures; candidate suppression rules with time-outs; characteristic patterns and scenario sub-logs |

### 7.1 From co-occurrence to sequences

The similarity measures of chapter [6](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#finding-related-alarms-and-the-paths-of-propagation) compress the relation of two alarms into one number. A sequence keeps what the number loses. That the high reactor temperature and the high reactor pressure are active together in 41 percent of their intervals is a fact about the alarm system; that the temperature alarm comes first, that the pressure alarm follows while the temperature alarm is still active, and that the cooler alarm comes only after both, is a description of what happens in the plant. Three uses follow from such descriptions. A sequence that follows one fault and no other is the signature of that fault. A sequence whose last alarm follows its predecessors almost every time makes that alarm predictable, and a predictable alarm is a candidate for suppression. And the sequences that recur in the log are the scenarios in which the operators work, which later chapters use to recognise floods and to design displays.

Sequence mining comes from market-basket analysis, where the question was which products are bought after which. Two things are different in alarm data and shape everything that follows. Alarms have durations, so two alarms can be related in more ways than before and after. And an alarm log is one long stream and not a collection of separate baskets, so it must be decided what counts as an occurrence and what a frequency is relative to. The multi-temporal sequences of Dörgő and Abonyi answer both points [[22], [46]].

### 7.2 Relations between alarm intervals

Point-based sequence mining reduces an alarm to its start and loses everything that the duration says. Two intervals can stand in thirteen qualitative relations in Allen’s interval algebra; for alarms, four of them, with the earlier-starting event named first, are enough [[47]]. Let e1=⟨s1,t1s,t1e⟩ and e2=⟨s2,t2s,t2e⟩ be two events with t1s≤t2s (fig. [7.1]).

![Figure 7.1](https://complexsystemsintelligence.github.io/alarmkit/book/main_web4x.svg)

Figure 7.1. The four temporal relations between an earlier-starting evente1and a later-starting event e2.

Each relation says something physical. Equal events start and end together: two alarms raised by the same cause at the same moment, usually redundant measurements. During means that the second alarm appeared and disappeared while the first was active: a disturbance within a disturbance, such as a short pressure excursion in the middle of a long temperature deviation. Overlaps means that the second alarm started while the first was active and outlived it, which is the typical picture of propagation: the upstream variable recovers while the downstream one is still disturbed. Before means that the first alarm had cleared when the second began, with a gap of at most the window ω; the connection is weaker, and the window decides how much weaker it may be. A tolerance absorbs the timestamp noise of the log, so that two alarms raised one scan apart still start together. The example 06_patterns/plot_01_multitemporal ([gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_01_multitemporal.html), [Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_01_multitemporal.ipynb)) works through the relations and the measures of the next section on a database of eight events.

### 7.3 Multi-temporal sequences and their measures

A multi-temporal sequence is a chain

| Φk=s0⇒R1s1⇒R2⋯⇒Rksk,Ri∈{E,B,D,O}, | (7.1) |
|---|---|

of k+1 states connected by k relations. A chain of events of the log matches the sequence if the events have the states s0,…,sk in this order and every consecutive pair stands in the required relation. The first event of a matching chain is its anchor.

Counting matching chains would be misleading, because one activation of s0 may be followed by several activations of s1 and would be counted several times. The measures therefore count anchors. The countc(Φk) is the number of distinct activations of s0 that start at least one matching chain, and the support divides it by the number of activations of the most frequent state of the log, Nmax:

| support(Φk)=c(Φk)Nmax. | (7.2) |
|---|---|

The transition confidence of the last step is the share of the anchors of the prefix that are extended by it,

| conf(sk∣Φk−1)=c(Φk)c(Φk−1), | (7.3) |
|---|---|

an estimate of the probability that sk follows in relation Rk once the prefix has occurred. The confidence of the whole sequence is the product of its transition confidences, the probability that the whole chain unfolds after an activation of s0. The improvement divides the transition confidence by the relative frequency of sk; like the lift of section [6.2](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#networks-of-propagation), it is one when the prefix tells nothing about the last state.

The example database of the thesis shows the definitions at work (fig. [7.2]). It has eight events: s1 in the intervals [1,4] and [5,8] minutes, s2 in [2,6], [10,15] and [16,18], s3 in [2,6], s4 in [5,15] and s5 in [11,14]. The most frequent state is s2 with three activations, so Nmax=3. Take the sequence s2⇒Bs2 with a window of four minutes. The first s2 ends at 6 and the second starts at 10, a gap of four minutes: a match. The second ends at 15 and the third starts at 16: a match. The third has no successor. Two of the three activations are anchors, so the count is 2, the support 2∕3, and the transition confidence 2∕3 as well, since the prefix s2 has three anchors. Take s1⇒Os4: the second s1, [5,8], overlaps s4, [5,15], the first does not; count 1, support 1∕3, transition confidence 1∕2. Finally s2⇒Ds5: the second s2, [10,15], contains s5, [11,14]; count 1 and transition confidence 1∕3. For a during relation the package reports as confidence the share of the contained state that lies within the containing one, here 1∕1: s5 never occurs outside s2, which is the information a suppression rule needs.

```
# the example database of the thesis (Table 4.2), times in minutes
toy = ak.AlarmLog(pd.DataFrame({
    "alarm": ["s1", "s2", "s3", "s1", "s4", "s2", "s5", "s2"],
    "start": [1, 2, 2, 5, 5, 10, 11, 16], "end": [4, 6, 6, 8, 15, 15, 14, 18]}).assign(
    start=lambda d: pd.to_datetime(d["start"], unit="m"), end=lambda d: pd.to_datetime(d["end"], unit="m")))
m = ak.MultiTemporalMiner(window="4min", min_support=0.3, min_confidence=0.3, min_count=1, max_length=2).fit(toy)
p = m.patterns_[m.patterns_["k"] > 0]
print(p[["pattern", "count", "support", "transition_confidence", "confidence"]].round(2).head(12).to_string(index=False))

```

Example 06_patterns/plot_01_multitemporal:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_01_multitemporal.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_01_multitemporal.ipynb)

![Figure 7.2](https://complexsystemsintelligence.github.io/alarmkit/book/figures/06_patterns/plot_01_multitemporal_1.png)

Figure 7.2. The alarm intervals of the example database of the thesis.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_01_multitemporal.ipynb)[Example `plot_01_multitemporal.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_01_multitemporal.html)

### 7.4 Mining frequent sequences

The number of possible sequences grows exponentially with their length: with n states and four relations there are n(4n)k sequences of k transitions. The search is feasible because the count is anti-monotone: every anchor of Φk is also an anchor of its prefix Φk−1, so a sequence cannot be more frequent than its prefix, and the extensions of an infrequent sequence need not be examined. This is the Apriori principle of frequent itemset mining, applied along the chain (algorithm [7.1]). The miner keeps, for every frequent sequence, the set of pairs of anchor and last event of its matching chains, and extends the chains by the events that follow the last event in one of the four relations.

![Algorithm\special {t4ht^+}](https://complexsystemsintelligence.github.io/alarmkit/book/main_web5x.svg)

MultiTemporalMiner(window="10min", min_support=0.1, min_confidence=0.2, min_count=2, max_length=5, relations=("E","B","D","O"), tolerance=0, max_duration=None, start_states=None, states=None)

window: the largest gap ω of the before relation; the most influential parameter. min_support, min_count: relative and absolute thresholds on the number of anchors; use min_count alone (min_support=0) when a few very frequent alarms would otherwise hide the rest. min_confidence: threshold on the confidence of the whole sequence. max_length: the largest number of transitions. tolerance: seconds within which two starts or ends count as equal. max_duration: clips long-standing events, which would otherwise contain everything that follows. start_states: mine only sequences that start with these states, for example the fault events. After fit: patterns_, one row per sequence; instances and instance_times return the matching chains and their durations.

The window decides what can be found, and it has a physical meaning: it is the longest pause in which the plant is still assumed to be dealing with the same disturbance. Too short a window cuts the chains of slow faults into pieces; too long a window connects unrelated events, and the number of sequences explodes. Starting the sequences at the fault events of four weeks of the benchmark plant, the number of frequent sequences grows from about 800 with a one-minute window to more than 6000 with thirty minutes, and it falls quickly as the confidence threshold is raised (fig. [7.3]). The window should be as long as the propagation of the slowest relevant fault and no longer; the delay distributions of section [7.6] give a way to measure it. The confidence threshold separates the sequences that explain a fault from those that merely happen after it.

```
rows = 
for w in (1, 2, 5, 10, 20, 30):
    mw = ak.MultiTemporalMiner(window=f"{w}min", min_support=0.0, min_count=3, min_confidence=0.2, max_length=3,
                               start_states=faults, max_duration=3600).fit(log)
    rows.append({"window_min": w, "n_patterns": int((mw.patterns_["k"] > 0).sum())})
print(pd.DataFrame(rows).to_string(index=False))

```

Example 06_patterns/plot_01_multitemporal:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_01_multitemporal.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_01_multitemporal.ipynb)

![Figure 7.3](https://complexsystemsintelligence.github.io/alarmkit/book/figures/06_patterns/plot_01_multitemporal_2.png)

Figure 7.3. Number of frequent multi-temporal sequences that start with a fault event as a function of the window (left) and, for a twenty-minute window, of the confidence threshold (right).

The result of a mining run is a table of hundreds or thousands of sequences, and its value depends on how it is read. Sorting by count shows what dominates the log, which is usually already known. Sorting by transition confidence at a minimum count shows the reliable regularities, the material of suppression rules. Filtering by the first state answers what follows a given alarm or fault, and filtering by the last state what precedes it. A high transition confidence with a low improvement is a warning: the last state is simply frequent, and follows everything.

### 7.5 Characterising faults by their alarm patterns

When the anchors are the fault events themselves, the sequences describe what each fault does to the alarm system. Dörgő and Abonyi measured the complexity of a fault by the number of characteristic sequences it starts and by their maximal length [[22]]. A fault with many long sequences is easy to recognise but floods the operator; a fault with few short ones is quiet and hard to isolate. The maximal confidence adds how reliably the fault produces its best sequence: a value of one means that at least one alarm chain follows every occurrence.

```
m = ak.MultiTemporalMiner(window="10min", min_support=0.0, min_count=3, min_confidence=0.3, max_length=3,
                          start_states=faults, max_duration=3600).fit(log)
cx = ak.diagnosis.fault_complexity(m.patterns_, faults)
print(cx.round(3).to_string(index=False))

```

Example 06_patterns/plot_02_fault_characterization:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_02_fault_characterization.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_02_fault_characterization.ipynb)

The faults of the benchmark plant span both ends (fig. [7.4]). The stuck feed valve (F1) starts more than 500 sequences of length three, and its feed tank high level alarm follows with certainty. The reboiler fouling (F6) and the cooler fouling (F9) start fewer than ten sequences, and the best of them reach a confidence of only 0.58 and 0.46: these slow faults raise different alarms each time, depending on the load and the operating mode at the moment they become visible. The step of the coolant supply temperature (F11) starts only four sequences, but they are certain, because the fault always enters the alarm system through the same coolant temperature alarm.

```
traces = res.log.alarms_only().segment("60s", min_events=2)
df = res.log.to_frame()
labels = 
for e in traces:
    lab = df[(df["start"] >= e.times[0]) & (df["start"] <= e.times[-1]) & (df["fault_id"] != 0)]["fault_id"]
    labels.append(int(lab.mode().iloc[0]) if len(lab) else 0)
fault_traces = traces.with_labels(labels).filter(mask=[lab != 0 for lab in labels])
sim = ak.diagnosis.fault_similarity(fault_traces, min_share=0.3)
print(ak.diagnosis.first_alarm_types(fault_traces).to_string(index=False))

```

Example 06_patterns/plot_02_fault_characterization:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_02_fault_characterization.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_02_fault_characterization.ipynb)

The Jaccard similarity of the alarm sets of the fault traces shows which faults an operator may confuse. Most pairs share less than a fifth of their alarms, but the reboiler fouling and the stuck-open decanter valve share 60 percent, because both end in the same column temperature and level alarms, and the stuck preheater and the high coolant supply temperature share 40 percent through the reactor temperature alarms. For such pairs the set of alarms is not enough; the order of the first alarms must tell them apart, and chapter [10](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#supporting-the-operator) returns to this question with classifiers. The table of first alarms printed by the example makes the same point from the other side: only the reflux pump trip always starts with the same alarm, and the cooler fouling starts with five different ones.

![Figure 7.4](https://complexsystemsintelligence.github.io/alarmkit/book/figures/06_patterns/plot_02_fault_characterization_1.png)

Figure 7.4. Complexity of the faults: number of characteristic sequences and their maximal length (left, logarithmic horizontal axis). Jaccard similarity of the alarm sets of the fault traces (right).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_02_fault_characterization.ipynb)[Example `plot_02_fault_characterization.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_02_fault_characterization.html)

### 7.6 Suppression rules

A sequence with a transition confidence close to one makes its last alarm predictable: whenever the prefix has occurred, the consequent follows. Such an alarm carries no new information for the operator, and the thesis proposed to suppress it dynamically while the prefix is active [[46]]. The transition confidence is the conditional probability P(sk∣Φk−1), so a rule is a small Bayes classifier that predicts the next alarm from the chain before it, and the threshold on the confidence is the certainty demanded of the prediction. Two properties make the scheme safe by construction. Only an annunciation that completes the chain of a rule is marked, so an alarm that arrives without its usual predecessors is always shown. And the rule suppresses the consequence, never the first alarm of the chain, which is the one closest to the cause.

SuppressionRules mines the sequences on a training period, keeps those whose transition confidence and count exceed thresholds, and marks the annunciations of a new log that the rules predict. With exclude_repeats the trivial rules of an alarm predicting its own repetition are dropped; they would hide a chattering alarm instead of fixing it.

SuppressionRules(min_confidence=0.8, min_count=3, min_length=1, exclude=None, exclude_repeats=True, miner=None)

min_confidence: threshold on the transition confidence; 0.8 in the thesis, higher where a wrongly hidden alarm would be costly. min_count: the number of past cases a rule must rest on. min_length: 1 allows rules with a single antecedent; 2 demands two predecessors and gives fewer, more specific rules. exclude: alarms that must never be suppressed, such as all priority-1 alarms and every alarm credited in a safety analysis. miner: the configured MultiTemporalMiner. After fit: rules_ with a review column; apply(log) marks the predicted annunciations, report(log) summarises them per alarm, approve(ids) records the review, and apply(log, approved_only=True) uses only the approved rules.

```
miner = ak.MultiTemporalMiner(window="5min", min_support=0.02, min_confidence=0.0, max_length=3, max_duration=3600)
rules = ak.SuppressionRules(min_confidence=0.8, min_count=5, miner=miner).fit(train)
print(len(rules.rules_), "rules; examples:")
print(rules.rules_.sort_values("count", ascending=False).head(6)[["antecedent", "relation", "consequent",
                                                                   "transition_confidence", "count"]]
      .round(3).to_string(index=False))
rep = rules.report(test)
print(rep.head(10).round(3))
marked = rules.apply(test).to_frame()
print("suppressible share of the test annunciations:", round(marked["suppressed"].mean(), 3))

```

Example 06_patterns/plot_03_suppression_rules:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_03_suppression_rules.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_03_suppression_rules.ipynb)

Trained on the first half of four weeks, nineteen rules pass a transition confidence of 0.8. The strongest describe the level wave of a feed disturbance: repeated reactor high level alarms predict the separator high level with a confidence of 0.87, and once the separator alarm has come as well, the column bottom high level follows with 0.98. On the second half the rules mark 6 percent of the annunciations as suppressible, with very different shares by alarm (fig. [7.5]): more than half of the column bottom level alarms and 40 percent of the separator level alarms are predicted by earlier alarms of the same wave, while less than a tenth of the compressor current alarms are. The test period is the honest measure. A rule is learned from the past, and what counts is how often its prediction came true on data it has not seen; the share of 6 percent is modest because the rules were asked to be right four times out of five and to rest on at least five cases.

![Figure 7.5](https://complexsystemsintelligence.github.io/alarmkit/book/figures/06_patterns/plot_03_suppression_rules_1.png)

Figure 7.5. Share of the annunciations of each alarm in the test period that the suppression rules predict.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_03_suppression_rules.ipynb)[Example `plot_03_suppression_rules.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_03_suppression_rules.html)

A rule also needs a time-out: how long should the consequent be expected after the antecedent? The distribution of the delays between two alarms answers this, and it shows how fast the malfunction spreads [[46]].

```
d = ak.patterns.transition_times(train, "R.L.HI", "SP.L.HI", window="30min")
print(len(d), "transitions; followed:", round(d.attrs["followed"], 2),
      "; median", d.median(), "s; 95 %:", d.quantile(0.95), "s")
print("lognormal fit: mu =", round(d.attrs["mu"], 2), "sigma =", round(d.attrs["sigma"], 2))

```

Example 06_patterns/plot_03_suppression_rules:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_03_suppression_rules.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_03_suppression_rules.ipynb)

The separator level alarm follows 99 percent of the reactor level alarms within half an hour, half of them within two minutes and 95 percent within eleven (fig. [7.6]). The distribution is strongly right-skewed and close to lognormal, which is typical of propagation times; its upper quantile is the natural time-out of the rule.

![Figure 7.6](https://complexsystemsintelligence.github.io/alarmkit/book/figures/06_patterns/plot_03_suppression_rules_2.png)

Figure 7.6. Distribution of the delay between the reactor high level alarm and the following separator high level alarm; the dashed line is the 95th percentile.

Suppression changes what the operator sees and is a change to a safety-related system. The package never removes an annunciation; apply marks it, and the rules are meant to be reviewed one by one by the engineer responsible for the alarm system, documented in the master alarm database and tested against the process safety requirements before they are switched on. The standards call the result designed suppression and require that the operator can always see what is suppressed and why [[5]]. Chapter [11](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#bringing-alarm-analytics-into-operation) shows how the rules are versioned and monitored.

### 7.7 Patterns on the levels of the plant hierarchy

Mining on the level of individual alarms splits one physical event into many variants that differ only in which tag happened to cross its limit first. In a plant with thousands of tags it also finds sequences between alarms that have nothing to do with each other beyond being frequent. Mining on the levels of the ISA-95 hierarchy first, and descending only into the frequent patterns, finds the general structure before the details and uses the structure to discipline the details [[22]]. HierarchicalTemporalMiner renames the alarms to their area or production unit, mines there, and repeats the mining on the next level with the constraint that the image of every pattern one level up, each state replaced by its parent, must be frequent there.

HierarchicalTemporalMiner(hierarchy, levels=("punit","alarm"), window="60s", min_support=0.01, min_confidence=0.01, min_count=5, max_length=4)

hierarchy: the PlantHierarchy. levels: from the top down; "tag" and "alarm" are allowed as the lowest levels. The other parameters are those of the miner and apply on every level. After fit: patterns_, a dictionary from level to pattern table; crossings(lower, upper) lists the patterns of the lower level whose consecutive states belong to different parents, the points where a malfunction passes from one unit to the next.

```
hm = ak.HierarchicalTemporalMiner(res.hierarchy, levels=("area", "punit", "alarm"), window="60s",
                                  min_count=10, min_support=0.0, min_confidence=0.02, max_length=3,
                                  max_duration=3600).fit(log)
flat = ak.MultiTemporalMiner(window="60s", min_count=10, min_support=0.0, min_confidence=0.02, max_length=3,
                             max_duration=3600).fit(log)
for lev, p in hm.patterns_.items():
    print(f"{lev:6s}: {int((p[’k’] > 0).sum()):5d} patterns")
print(f"flat  : {int((flat.patterns_[’k’] > 0).sum()):5d} patterns on the alarm level without the hierarchy")
cross = hm.crossings("alarm", "punit")
print(cross.head(8)[["pattern", "from_parent", "to_parent", "transition_confidence", "count"]].round(3)
      .to_string(index=False))

```

Example 06_patterns/plot_04_hierarchical:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_04_hierarchical.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_04_hierarchical.ipynb)

On the benchmark plant, 648 sequences are frequent on the level of areas and 1656 on the level of production units; the constrained search finds 1154 sequences on the level of alarms, fewer than the 1413 of the unconstrained flat search, because alarm combinations that do not refine a frequent unit-level pattern are not explored. The most informative patterns are those that cross unit boundaries: a low reflux of the condenser is followed by a high decanter level and by a low top composition of the column with a confidence of 0.94 (fig. [7.7]). The crossings are read as a list of interfaces: each names the alarm through which a disturbance leaves one unit and the alarm through which it enters the next, which is where a first-out indication or a suppression rule belongs.

![Figure 7.7](https://complexsystemsintelligence.github.io/alarmkit/book/figures/06_patterns/plot_04_hierarchical_1.png)

Figure 7.7. Frequent four-step sequences on the level of production units. Each line is a sequence; its width is proportional to the support.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_04_hierarchical.ipynb)[Example `plot_04_hierarchical.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_04_hierarchical.html)

### 7.8 Compressing alarm traces into a grammar

Patterns of fixed length miss the structure of longer traces. Bántay et al. compressed whole alarm and action traces with a grammar: the most frequent pair of adjacent symbols is replaced by a new symbol, and the replacement is repeated until no pair is frequent enough [[48]]. Take the three traces abcab, abcd and cab. The pair ab occurs four times and becomes R0, which gives R0cR0, R0cd and cR0. Now the pair R0c occurs twice and becomes R1: R1R0, R1d, cR0. No pair occurs twice any more. The grammar has two rules, R0→ab and R1→abc, the twelve symbols of the traces became six, and the rules are the recurring building blocks of the traces. The method has one parameter, the number of times a pair must occur, and it needs no window, no relations and no thresholds on confidence. The rules of the grammar are the characteristic patterns of the log, of any length, and the compressed traces are shorter sequences on which every later method runs faster.

```
traces = alk.episodes(by="trace", min_events=2)
cp = ak.patterns.characteristic_patterns(traces, min_count=20)
print(len(traces), "traces;", len(cp), "characteristic patterns")
print(cp.head(10).assign(pattern=lambda d: d["pattern"].map(" > ".join)).round(3).to_string(index=False))
comp, grammar = ak.patterns.compress(traces, min_count=20)
raw = sum(len(ak.patterns.run_length_compress(s)) for s in traces.sequences)
print("symbols:", raw, "->", sum(len(s) for s in comp))

```

Example 06_patterns/plot_05_compression:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_05_compression.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_05_compression.ipynb)

The 2726 traces of the alkylation plant, alarms and operator actions together, give 115 characteristic patterns, and the grammar shortens the traces from 27,165 to 18,924 symbols after run-length encoding. The most frequent pattern is an alarm pair, A309 followed by A330, that appears in almost three hundred traces in either order; the others are routines of the operators, such as the actions O1084 and O1085 that follow each other in more than two hundred traces (fig. [7.8]). A routine that runs the same way hundreds of times is a candidate for an operating procedure or for automation, and the alarm pair is the same pair that led the list of unanswered alarms in section [3.4](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#the-operators-perspective): two alarms that always come together and are almost never acted on.

![Figure 7.8](https://complexsystemsintelligence.github.io/alarmkit/book/figures/06_patterns/plot_05_compression_1.png)

Figure 7.8. The most frequent characteristic patterns of the alkylation plant and the share of all events they explain.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_05_compression.ipynb)[Example `plot_05_compression.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_05_compression.html)

### 7.9 Partitioning the log by its patterns

A process model mined from a whole alarm and event log is unreadable, because the log mixes every scenario of the plant. Bántay and Abonyi proposed to let the frequent patterns divide it [[49]]: the traces that contain the same frequent itemset or sequence describe the same scenario, and their sub-log, after the events that are rare in it are removed, gives a small model of that scenario. partition_log builds the sub-logs from the characteristic patterns of the grammar or from any list of patterns, and process_model_metrics measures the models with the indicators of the paper, among them the definitive index, the share of event pairs that occur together in at least one trace.

```
table, parts = ak.patterns.partition_log(traces, min_count=40, top=8, min_event_share=0.3)
print(table.round(3).to_string(index=False))

```

Example 06_patterns/plot_06_log_partition:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_06_log_partition.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_06_log_partition.ipynb)

The eight most frequent patterns of the alkylation plant select sub-logs of 200 to 500 traces. Some are operator routines with a handful of actions and hundreds of variants in their order; the sub-log of the alarm pair A309 and A330 contains 286 traces in only six variants.

```
rows = {"whole log": process_model_metrics(process_map(traces, min_count=5), traces)}
for name, sub in parts.items():
    rows[name] = process_model_metrics(process_map(ak.EpisodeSet.from_sequences(sub), min_count=5), sub)
metrics = pd.DataFrame(rows).T
print(metrics.round(3).to_string())

```

Example 06_patterns/plot_06_log_partition:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_06_log_partition.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_06_log_partition.ipynb)

The process map of the whole log has 224 events and 630 transitions, and only 18 percent of its event pairs ever meet in a trace: it is a union of unrelated scenarios. The models of the sub-logs have two to ten events, and their definitive index is one (fig. [7.9]). Each of them can be drawn, read and discussed with the operators, which is the purpose of a process model.

![Figure 7.9](https://complexsystemsintelligence.github.io/alarmkit/book/figures/06_patterns/plot_06_log_partition_1.png)

Figure 7.9. Size of the process model and definitive index of the whole alkylation log and of the sub-logs defined by its eight most frequent patterns.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/06_patterns/plot_06_log_partition.ipynb)[Example `plot_06_log_partition.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_06_log_partition.html)

### 7.10 Choosing a pattern method

The methods of this chapter differ in what they assume about the data and in what they return (table [7.1]). Multi-temporal mining needs return-to-normal times and rewards them with relations that have physical meaning; it is the method for plants whose logs are complete and whose questions concern specific faults or specific alarms. It has the most parameters, and the window must be chosen with knowledge of the process. Hierarchical mining is the same method made usable for large plants. Grammar compression needs only the order of events, has one parameter, and works on logs with activation times only, such as the alkylation log; it gives patterns of any length but says nothing about durations or overlaps. The partition is a way of using patterns, whatever their source, to obtain readable process models.

A practical sequence of work is to compress first, because it costs nothing and shows what recurs; to mine multi-temporal sequences around the patterns and faults of interest; and to turn into suppression rules only those sequences that survive a test on later data and a review by the people responsible for the plant.

Table 7.1. The pattern methods of this chapter: what they need, what they return, and when to choose them.

| Method | Needs | Returns | Choose when |
|---|---|---|---|
| MultiTemporalMiner | activation and return times; a window | sequences with relations, support, confidence | explaining faults; preparing suppression rules |
| fault_complexity, fault_similarity | fault events in the log | number, length and confidence of sequences per fault; overlap of faults | judging which faults the alarms can identify |
| SuppressionRules | training and test period | rules with confidence and count; predicted annunciations | reducing consequential alarms under review |
| transition_times | two alarms | distribution of their delay | choosing windows and time-outs |
| HierarchicalTemporalMiner | plant hierarchy | patterns per level; unit crossings | large plants; tracing spill-over between units |
| compress, characteristic_patterns | order of events only | grammar rules of any length; compressed traces | logs without durations; first look; input of prediction |
| partition_log | traces and patterns | sub-logs and their process models | making process maps readable |
