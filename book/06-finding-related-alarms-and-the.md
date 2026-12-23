# 6 Finding related alarms and the paths of propagation

> A malfunction rarely raises one alarm. It travels through the plant along material, energy and control connections, and the alarms it raises on its way are related in time.

Source: https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html

## Chapter 6
Finding related alarms and the paths of propagation

A malfunction rarely raises one alarm. It travels through the plant along material, energy and control connections, and the alarms it raises on its way are related in time. This chapter measures how alarms belong together: by the overlap of their activity, by the lag between them, by the direction of the information flow, and by the network of production units that the alarms connect.

| Lifecycle stage | Rationalisation (C) for redundant alarms; detailed design (D) for grouping and suppression; operation (F) for finding the origin of a disturbance |
|---|---|
| The standards ask | Each alarm is unique: no two alarms indicate the same condition; consequential alarms are identified and handled by design; the cause of a flood can be traced |
| Question | Which alarms belong together, which of them are duplicates, and in which direction does a disturbance travel through the plant? |
| Input | Cleaned alarm log with activation and return times; plant hierarchy; optionally process data |
| Result | Similarity matrix and groups of alarms; redundant pairs; a directed network of propagation between alarms or units |

Two alarms can be related for three different reasons, and the remedies differ. They may be redundant: two measurements of the same physical quantity, or a quantity and its direct consequence, so that one alarm always accompanies the other; one of them can be removed or the two grouped. They may be consequential: one alarm follows the other after the time the process needs to carry the disturbance from one place to the next; the later alarm can be suppressed while the earlier one is active, and the earlier one is closer to the cause. Or they may have a common cause: both follow a third event and have no direct connection. Symmetric measures of co-activity find the first kind, measures with a time order the second, and only measures that condition on the past can begin to separate the second from the third. The three sections of this chapter follow this order, and each method answers a little more than the previous one at the price of more data and more care.

All of them work on the cleaned log of chapter [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing), because a chattering alarm correlates with everything that happens while it chatters.

### 6.1 Similarity of alarm activity

The simplest representation of an alarm log for correlation is binary: the time is cut into intervals, and an alarm is 1 in an interval if it was active (or annunciated) there. Two alarms are similar if their ones coincide. With a the number of intervals in which both alarms are active, b and c the intervals in which only one of them is, and d the intervals in which neither is, the Jaccard coefficient a∕(a+b+c) ignores the common quiet intervals, which dominate every alarm log; the Sorgenfrei coefficient a2∕((a+b)(a+c)) penalises pairs of very different frequency, the Ochiai coefficient a∕(a+b)(a+c) is the cosine of the two binary vectors, and the ϕ coefficient is their Pearson correlation [[38]]. A small example shows the differences. Over a thousand one-minute intervals, let alarm A be active in 40, alarm B in 50, and both in 30. Then a=30, b=10, c=20 and d=940. The Jaccard coefficient is 30∕60=0.50: in half of the intervals in which at least one of the two is active, both are. The Ochiai coefficient is 30∕40⋅50=0.67 and the Sorgenfrei coefficient its square, 0.45. A naive agreement rate (a+d)∕1000=0.97 would call the two alarms almost identical, and it would say the same of any two rare alarms; this is why every useful measure leaves d out. The choice among the others is a matter of scale: Jaccard is the easiest to explain and the strictest, and thresholds are not transferable from one coefficient to another.

Small timing differences, a common feature of alarms raised by one cause on different sensors, would make the coincidence fragile; alarm_similarity therefore dilates the binary sequences by a few intervals before comparing them, the idea behind the alarm similarity colour map (ASCM) of Kondaveeti et al. [[28]].

```
for meth in ("jaccard", "sorgenfrei", "ochiai", "phi"):
    Sm = ak.alarm_similarity(log, method=meth, dilate=1, min_count=10)
    print(f"{meth:11s} CL.T.HI~SP.T.HI = {Sm.loc[’CL.T.HI’, ’SP.T.HI’]:.2f}   R.T.HI~R.P.HI = {Sm.loc[’R.T.HI’, ’R.P.HI’]:.2f}")
lag = ak.correlation.lagged_correlation(log, "R.T.HI", "R.P.HI", freq="30s", max_lag=20)
print("best lag of R.P.HI after R.T.HI:", lag.idxmax() * 30, "s")

```

Example 05_correlation/plot_01_similarity_map:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_01_similarity_map.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/05_correlation/plot_01_similarity_map.ipynb)

The four coefficients rank the pairs in the same order but on different scales: the redundant temperature pair of the separator and the cooler scores 0.60 with Jaccard and 0.77 with Ochiai, and the pair formed by the reactor temperature and pressure alarms scores 0.41 and 0.62. The lagged correlation of the second pair [[39]] peaks when the pressure alarm is shifted by 210 seconds, which is the time the temperature needs to raise the pressure through the vapour pressure of the reactor content; correlation_delays computes the best lag of every pair.

Ordering the alarms so that similar ones sit next to each other turns the similarity matrix into a map of the alarm system. AlarmClusterer does the ordering by hierarchical clustering on 1−S and cuts the tree at a similarity threshold; each cluster is a group of alarms that are raised together and are candidates for grouping, for a common first-out indication or for removal of the redundant members.

Hierarchical clustering starts with every alarm as its own group and repeatedly joins the two most similar groups, the similarity of two groups being the average similarity of their members. The sequence of joins is a tree, and cutting the tree at a similarity threshold gives the groups. The tree also gives an order of the alarms in which the members of each group are neighbours, and in this order the similarity matrix shows the groups as dark squares on the diagonal.

AlarmClusterer(method="jaccard", threshold=0.5, freq="1min", mode="active", dilate=1, min_count=3, linkage="average")

freq: width of the time bins; it should be close to the time an alarm typically stays active, and shorter bins need more dilate. mode: "active" compares the periods of activity, "start" only the activations, which is the right choice for logs without return times. dilate: bins by which an alarm is extended on both sides to tolerate timing differences. threshold: similarity at which the tree is cut; lower values give fewer, larger groups. min_count: alarms with fewer activations are left out, because their similarities are not reliable. After fit: groups_, labels_ and similarity_.

```
S = ak.alarm_similarity(log, freq="1min", mode="active", method="jaccard", dilate=1, min_count=10)
cl = ak.AlarmClusterer(method="jaccard", threshold=0.4, min_count=10).fit(log)
print(len(S), "alarms;", len(cl.groups_), "groups, the largest:")
for g in cl.groups_[:4]:
    print("  ", g)
print(ak.correlation.redundant_pairs(log, threshold=0.6, min_count=10).head(5).round(2).to_string(index=False))

```

Example 05_correlation/plot_01_similarity_map:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_01_similarity_map.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/05_correlation/plot_01_similarity_map.ipynb)

Of the 56 alarms that were annunciated at least ten times, ten groups have more than one member (fig. [6.1]). The largest collects the low temperature and pressure alarms of the reactor, the cooler and the separator, which move together whenever the reaction section cools down; the second contains the compressor current, pressure and temperature alarms and the recycle flow alarm, which a compressor trip raises in one step, and its two most similar members, the low motor current and the low-low suction pressure, coincide in 89 percent of their active intervals. Groups like these are where rationalisation starts: one alarm of the group may carry the message for all. A group is evidence and not yet a decision. Two alarms with a similarity of 0.9 may still both be needed if they are the response points of two different operators, or if one of them is the independent check that a safety analysis relies on; the function redundant_pairs lists the candidates, and the review decides.

![Figure 6.1](https://complexsystemsintelligence.github.io/alarmkit/book/figures/05_correlation/plot_01_similarity_map_1.png)

Figure 6.1. Jaccard similarity of the alarms of the benchmark plant after dilation by one minute, ordered by hierarchical clustering. Dark blocks on the diagonal are groups of alarms raised together.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/05_correlation/plot_01_similarity_map.ipynb)[Example `plot_01_similarity_map.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_01_similarity_map.html)

Co-activity is not the only way two alarms can belong together. Borrowing from natural language processing, Cai et al. treated alarms as words and alarm sequences as sentences [[40]]: alarms that appear in the same contexts receive similar vectors, even if they are never active in the same interval, as the high and the high-high alarm of one variable in different episodes. AlarmEmbedding computes such vectors without a training loop, by a singular value decomposition of the positive pointwise mutual information of the co-occurrences within a few positions of the traces.

```
traces = log.alarms_only().segment("60s", min_events=2)
emb = ak.correlation.AlarmEmbedding(n_components=8, window=3, min_count=10).fit(traces)
for a in ("R.T.HI", "K.P.LL", "CO.RF.LO"):
    print(a, "->", [(b, round(v, 2)) for b, v in emb.most_similar(a, 3)])

```

Example 05_correlation/plot_01_similarity_map:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_01_similarity_map.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/05_correlation/plot_01_similarity_map.ipynb)

The nearest neighbours of the reactor high temperature alarm are its own high-high alarm and the coolant temperature and reactor pressure alarms; those of the low-low suction pressure are the other alarms of a compressor trip. The embedding is also a compact numerical representation of alarms for any later model.

### 6.2 Networks of propagation

Similarity is symmetric and blind to order, while propagation has a direction. Counting how often an alarm in unit u is followed within a window ω by an alarm in unit v gives the transition count nuv and the confidence nuv∕nu of the transition. Frequent units follow everything, so the confidence of a transition into a busy unit is high even when there is no physical connection. The lift

| lift(u→v)=nuv∕nuPω(v), | (6.1) |
|---|---|

with Pω(v) the probability that a window of length ω contains an alarm of v at all, corrects for this: a lift of one means that u tells nothing about v. Two further measures of the process-mining literature describe the direction. The dependency of van der Aalst et al., (nuv−nvu)∕(nuv+nvu+1) [[41]], is close to one when u is followed by v but not the other way round, and the directionality (cuv−cvu) compares the confidences. Bántay et al. used these quantities to draw the process map of alarms and operator actions [[42]]; PropagationNetwork builds the same network on any level of the plant hierarchy.

A count shows why the correction matters. Suppose unit u raised 100 alarms and 20 of them were followed within a minute by an alarm of unit v; the confidence of u→v is 0.2. If v is a quiet unit that has an alarm in one minute out of a hundred, the lift is 0.2∕0.01=20, and the transition is twenty times more frequent than chance. If v is a busy unit with an alarm in one minute out of five, the same 20 transitions give a lift of one: u says nothing about v, and the edge is dropped.

PropagationNetwork(window="60s", hierarchy=None, level=None, min_count=3, min_confidence=0.05, min_lift=1.0, net_direction=True)

window: time within which a following alarm counts as a transition; it should cover the transport and response times between neighbouring units and no more. hierarchy, level: aggregate the alarms to a level of the plant hierarchy before counting; without them the network is built on alarms. min_count, min_confidence, min_lift: an edge must pass all three; raise min_lift when a few busy units dominate. net_direction: keep only the stronger direction of each pair. After fit: edges_ with count, confidence, lift, dependency and directionality; graph_; centrality() with PageRank, betweenness and a source score that is positive for units that precede more than they follow.

```
net = ak.PropagationNetwork(window="60s", hierarchy=res.hierarchy, level="punit", min_count=5,
                            min_confidence=0.02, min_lift=2.0).fit(log)
print(net.edges_.head(8).round(3).to_string(index=False))
print(net.centrality()[["pagerank", "betweenness", "source_score"]].round(3).head(6))

```

Example 05_correlation/plot_02_propagation:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_02_propagation.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/05_correlation/plot_02_propagation.ipynb)

On the level of production units the network reproduces the flowsheet (fig. [6.2]). The strongest edges run from the cooler to the separator and the reactor, from the reactor to the separator, and from the separator and the column to the reboiler. The edge from the cooler to the separator has a lift of 23 and a directionality of 0.46: half of the cooler alarms are followed by a separator alarm within a minute, the reverse almost never happens. The PageRank of the units [[43]] ranks the reboiler first, because every path of the column ends there; it is the unit where malfunctions arrive, not where they start, and the negative source score of the reboiler and the separator says the same. The feed tank and the preheater, where several faults start, have small but positive source scores.

![Figure 6.2](https://complexsystemsintelligence.github.io/alarmkit/book/figures/05_correlation/plot_02_propagation_1.png)

Figure 6.2. Directionality of alarm transitions between production units (left; blue: the row unit precedes the column unit) and the propagation network after the chance correction with a lift of at least two (right). Node size is proportional to the number of alarms.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/05_correlation/plot_02_propagation.ipynb)[Example `plot_02_propagation.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_02_propagation.html)

### 6.3 Direction of information flow

Transitions counted within a window confuse cause and coincidence when two alarms are raised by a third, earlier one. Transfer entropy asks a sharper question: does the past of alarm x reduce the uncertainty about the next value of y beyond what the past of y already tells? For binary sequences with histories of length k,

| Tx→y=∑p(yt+1,𝐲t(k),𝐱t−ℓ(k))log⁡p(yt+1∣𝐲t(k),𝐱t−ℓ(k))p(yt+1∣𝐲t(k)), | (6.2) |
|---|---|

and Hu et al. applied it to alarm sequences to find the alarm that starts a propagation [[44]]. Two extreme cases give the scale. If x is a fair coin and y repeats it one step later, the past of y says nothing about its next value and the past of x says everything: the transfer entropy from x to y is one bit, and from y to x zero. If the two are independent, both are zero. Alarm sequences lie close to the second case in absolute terms, because an alarm is inactive most of the time and there is little uncertainty to remove; the values are small, and only their comparison with each other and with chance is meaningful. The history length k and the lag ℓ are the parameters: k of one or two is all that binary alarm data of realistic length can support, since the number of probabilities to estimate grows as 22k+1, and the lag is set to the expected propagation time in bins. Transfer entropy is never exactly zero in finite data, so transfer_entropy_matrix compares each value with the values obtained after the source sequence is shifted randomly in time, and reports the share of such surrogates that reach the observed value as a p-value.

```
alarms = ["R.CWT.HI", "R.T.HI", "R.P.HI", "SP.T.HI", "SP.P.HI", "CL.T.HI", "K.T.HI"]
te = ak.causality.transfer_entropy_matrix(log, alarms, freq="30s", mode="active", k=2, lag=2, n_surrogates=19)
print(te.head(8).round(4).to_string(index=False))

```

Example 05_correlation/plot_03_transfer_entropy:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_03_transfer_entropy.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/05_correlation/plot_03_transfer_entropy.ipynb)

Among the seven temperature and pressure alarms of the reaction section, the strongest flows go from the cooler outlet temperature to the separator temperature and pressure, from the reactor pressure to the separator temperature, and from the coolant temperature and the reactor temperature to the reactor pressure (fig. [6.3]). Each of them is higher than all nineteen surrogates. The values are small, a few thousandths of a bit per interval, because the alarms are inactive most of the time; their order, and not their size, carries the information. The flows agree with the propagation network built from unit-level transitions and add the direction inside the units.

![Figure 6.3](https://complexsystemsintelligence.github.io/alarmkit/book/figures/05_correlation/plot_03_transfer_entropy_1.png)

Figure 6.3. Transfer entropy (bits per 30-second interval) from the row alarm to the column alarm in the reaction section of the benchmark plant.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/05_correlation/plot_03_transfer_entropy.ipynb)[Example `plot_03_transfer_entropy.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_03_transfer_entropy.html)

Where the process measurements behind the alarms are available, the same question can be asked of them. Granger causality is the linear counterpart of transfer entropy: x causes y if the past of x improves an autoregressive prediction of y, which an F-test decides [[45]].

```
X = res.X[["R.CWT", "R.T", "R.P", "CL.T", "SP.T", "SP.P"]]
g = ak.causality.granger_matrix(X, order=2, step=12)           # one-minute sampling
print(g.head(6).round(3).to_string(index=False))

```

Example 05_correlation/plot_03_transfer_entropy:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_03_transfer_entropy.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/05_correlation/plot_03_transfer_entropy.ipynb)

On one-minute samples of the six variables behind the alarms above, the strongest relation again runs from the cooler outlet temperature to the separator temperature, followed by the relations from the reactor pressure to the separator. The reverse direction from the separator to the cooler is also significant, though half as strong: the gas recycle and the control loops close the path, and in a plant with recycles pairwise causality measures show feedback as two-way causation. The alarm-based analysis, which sees only the excursions beyond the limits, gave the cleaner picture here.

### 6.4 Choosing a measure of relatedness

The measures form a ladder (table [6.1]). Similarity is the first step in every plant: it needs nothing but the log, it has one parameter that matters, and its result, a list of groups, is directly usable in rationalisation. The propagation network is the next step when the question is where disturbances come from; it is most readable on the level of units, where the flowsheet is there to check it against. Transfer entropy and Granger causality are worth their cost for a handful of alarms or variables around a specific problem, never for a whole plant: with n alarms there are n(n−1) ordered pairs to test, and the surrogates multiply the work.

None of the measures proves causation. All of them are computed from what happened to happen in the recorded period, and a recycle stream or a control loop makes the effect feed back into its cause. The result is a hypothesis for the process engineer, who has the flowsheet; where the measure and the flowsheet agree, the result can be used, and where they disagree, one of them has something to teach.

Table 6.1. The measures of this chapter: what each detects, what it needs, and when to choose it.

| Method | Detects | Needs | Choose when |
|---|---|---|---|
| alarm_similarity, AlarmClusterer | alarms active together | log with return times (or activations only) | first look; redundant alarms and groups for rationalisation |
| lagged_correlation, correlation_delays | the typical delay between two alarms | the same | setting windows and time-outs |
| AlarmEmbedding | alarms that occur in the same contexts | traces | alarms that replace each other; features for later models |
| PropagationNetwork | which unit or alarm precedes which, beyond chance | log, hierarchy | tracing the path of disturbances; choosing first-out alarms |
| transfer_entropy_matrix | direction of information flow between alarms | long log, few alarms | separating cause from consequence in one section |
| granger_matrix | linear predictive causality between variables | process data | the measurements are available and roughly linear |

Correlation, transitions, transfer entropy and Granger causality rank related alarms; they do not explain how a malfunction unfolds step by step. That requires the temporal patterns of the next chapter.
