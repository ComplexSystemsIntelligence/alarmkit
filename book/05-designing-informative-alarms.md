# 5 Designing informative alarms

> A good alarm is raised when, and only when, the operator has something to do. This chapter treats the design of alarms from three directions: the trade-off between false alarms, missed alarms and detection delay of a single limit…

Source: https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html

## Chapter 5
Designing informative alarms

A good alarm is raised when, and only when, the operator has something to do. This chapter treats the design of alarms from three directions: the trade-off between false alarms, missed alarms and detection delay of a single limit with deadbands and delay-timers; limits chosen by a decision tree so that the alarms identify faults; and alarms that look at many variables at once or follow the operating mode.

| Lifecycle stage | Identification (B) and detailed design (D); the result enters rationalisation (C) |
|---|---|
| The standards ask | Every alarm indicates an abnormal condition that requires a response; limits leave the operator enough time to respond; deadbands and delays suit the signal; alarms that depend on the operating state are designed as such |
| Question | Where should a limit be, and with which deadband and delay, so that the alarm is raised when something is wrong and identifies what it is? |
| Input | Process data with known normal and abnormal periods, from a simulator, from tests, or from annotated history |
| Result | Limits, deadbands and delay-timers with their false alarm rate, missed alarm rate and detection delay; the set of variables worth alarming |

### 5.1 False alarms, missed alarms and delay

Process variables are noisy, and their values in normal and abnormal operation overlap. Let q(x) and p(x) be the densities of a variable x in normal and in abnormal operation and xtp the trip point of a high alarm. The false alarm rate and the missed alarm rate are

| FAR=∫xtp∞q(x)dx,MAR=∫−∞xtpp(x)dx, | (5.1) |
|---|---|

and moving the limit trades one for the other [[33]]. The receiver operating characteristic draws the whole trade-off.

A numerical example fixes the ideas. Let the variable be normally distributed with unit variance, with mean 0 in normal operation and mean 2 during the fault, and let the limit be halfway, at 1. Then FAR=MAR=1−Φ(1)=0.159: one sample in six raises a false alarm, and one faulty sample in six is missed. Moving the limit to 1.5 gives FAR=0.067 and MAR=0.309; moving it to 0.5 gives the mirror image. No position of the limit makes both rates small, because the two distributions overlap; the limit only chooses which error to prefer. The choice belongs to the rationalisation: where a missed alarm has severe consequences the limit moves towards the normal region and the false alarms are accepted, and where the consequence is minor the limit moves away.

The example of the package takes the reactor temperature of the benchmark plant in normal operation and while the coolant valve is stuck (fault 3).

```
x = res.X["R.T"]
normal = x[res.labels == 0].to_numpy()
abnormal = x[res.labels == 3].to_numpy()          # reactor coolant valve stuck closed
table = ak.design.roc_table(normal, abnormal, high=True)
best = ak.design.optimal_limit(normal, abnormal, weight=0.5)
current = res.mad.limits()["R.T"]["HI"]
print("current HI limit", round(current, 2), "-> FAR/MAR", np.round(ak.design.far_mar(normal, abnormal, current), 3))
print("balanced limit  ", round(best, 2), "-> FAR/MAR", np.round(ak.design.far_mar(normal, abnormal, best), 3))

```

Example 04_design/plot_01_far_mar:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_01_far_mar.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/04_design/plot_01_far_mar.ipynb)

The configured limit, placed outside everything seen on a fault-free reference day, gives a false alarm rate of 0.5 percent of the normal samples and misses 8 percent of the abnormal ones; the limit that balances the two rates is half a degree lower and halves the missed alarms at the price of three times more false alarms (fig. [5.1]). Which point is right depends on the consequence of a missed alarm, not on statistics.

![Figure 5.1](https://complexsystemsintelligence.github.io/alarmkit/book/figures/04_design/plot_01_far_mar_1.png)

Figure 5.1. False and missed alarm rate of the reactor temperature alarm as a function of the limit (left; dashed: the configured limit) and the ROC curve (right).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/04_design/plot_01_far_mar.ipynb)[Example `plot_01_far_mar.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_01_far_mar.html)

Deadbands and delay-timers change the trade-off. Adnan, Izadi and Chen modelled an alarm with these elements as a Markov chain whose states count the consecutive samples beyond (or within) the limit [[34]]. With independent samples, the probability p that a sample exceeds the limit and the probability r that it lies inside the deadband-shifted limit define the transitions; the stationary distribution in normal operation gives the false alarm rate, in abnormal operation the missed alarm rate, and the expected hitting time of the alarm states from the no-alarm state gives the expected detection delay (EDD). For an on-delay of n samples and no deadband, for example, the alarm needs n consecutive exceedances and

| EDD=∑k=1np−ksamples. | (5.2) |
|---|---|

In the numerical example, the probability of an exceedance is 0.159 in normal and 0.841 in abnormal operation. A two-sample on-delay raises the alarm only after two consecutive exceedances, so the false alarm rate falls to 0.1592=0.025, a sixfold improvement. The price has two parts. During the fault the alarm is now active only while the last two samples both exceeded the limit, so the missed alarm rate rises to 1−0.8412=0.293; and the expected detection delay grows from 1∕0.841=1.2 to 1∕0.841+1∕0.8412=2.6 samples. An off-delay of two samples does the opposite: it holds the alarm through single returns, which lowers the missed alarm rate to 0.025 and raises the false alarm rate to 0.293. On-delays buy fewer false alarms with delay and missed alarms; off-delays buy fewer missed alarms, and less chatter, with false alarm time. Good designs combine a short on-delay with a longer off-delay.

The function markov_performance solves the chain for any combination; evaluate_alarm estimates the probabilities from recorded data, and design_alarm searches a grid of limits, deadbands and delays for the lowest weighted cost.

design_alarm(normal, abnormal, limits=None, deadbands=(0,), on_delays=(1,), off_delays=(1,), weights=(1, 1, 0), max_far=None, max_edd=None)

normal, abnormal: samples of the variable in the two conditions. limits, deadbands, on_delays, off_delays: the grid to search, delays in samples. weights: the weights of the false alarm rate, the missed alarm rate and the expected detection delay in the cost; they encode the consequences and are the only subjective input. max_far, max_edd: hard constraints, for example the detection delay that the process safety time allows. The result is a table of all settings sorted by cost, to be read as a list of candidates and not as a single optimum.

```
grid = ak.design.design_alarm(normal, abnormal, limits=[best], deadbands=(0.0, 0.5, 1.0),
                              on_delays=(1, 2, 3, 5), off_delays=(1, 3), weights=(1, 1, 0.01))
print(grid.head(6).round(4).to_string(index=False))

```

Example 04_design/plot_01_far_mar:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_01_far_mar.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/04_design/plot_01_far_mar.ipynb)

At the balanced limit, a two-sample on-delay with a three-sample off-delay reduces the false alarm rate from 1.6 percent to less than 0.1 percent and the missed alarm rate to practically zero, for an expected delay of about two samples — ten seconds. Figure [5.2] shows the price of longer delays: every additional sample of on-delay lowers the false alarm rate by one to two orders of magnitude and adds a little more than one sample of expected delay, while the missed alarm rate grows. A wide deadband alone does the opposite of what is wanted at this limit: with a deadband of one degree, an alarm raised by noise stays active for long, and the false alarm rate of the undelayed alarm jumps to 44 percent.

Filtering the signal before it is compared with the limit is the third classical remedy [[27]]: a moving average narrows both distributions, so both error rates fall, again at the price of delay. filter_signal offers moving-average, exponentially weighted and median filters.

```
for n in (1, 6, 12):                                   # moving average over n samples
    far, mar = ak.design.far_mar(ak.design.filter_signal(normal, "ma", n),
                                 ak.design.filter_signal(abnormal, "ma", n), 160.5)
    print(f"moving average of {n:2d} samples: FAR {far:.4f}  MAR {mar:.4f}")

```

Example 04_design/plot_01_far_mar:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_01_far_mar.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/04_design/plot_01_far_mar.ipynb)

A moving average over twelve samples, one minute, lowers the false alarm rate at the balanced limit from 1.6 to 0.9 percent and the missed alarm rate from 4.0 to 0.8 percent. The filter and the delay-timer answer the same problem; the filter is the better choice against measurement noise, the delay-timer against short real excursions.

![Figure 5.2](https://complexsystemsintelligence.github.io/alarmkit/book/figures/04_design/plot_01_far_mar_2.png)

Figure 5.2. False alarm rate against expected detection delay for on-delays ofn=1–5samples and three deadbands, from the Markov analysis of the reactor temperature alarm.

### 5.2 Limits that identify faults

The design above judges each alarm alone. An operator, however, reads alarms together: the co-occurrence of a few alarms is the fingerprint of a malfunction. Dörgő, Palazoglu and Abonyi turned this observation into a design method [[35]]: if the alarms should identify faults, the limits should be placed where they separate the faults from normal operation and from each other. That is a classification problem, and a decision tree solves it in a way an operator can read.

A binary decision tree splits the data by tests xk≤κ, choosing at every node the variable and the threshold that most increase the purity of the classes (Gini index or entropy). Every test is an alarm limit: the variable xk is alarmed, and the side of the split that holds fewer normal samples is the alarm side. Variables that the tree does not use need no alarm for fault identification, and the tree itself is the rule that turns the alarms into a diagnosis. The variables to alarm and their limits are chosen in one step.

A split is chosen by its impurity. For a node with class shares πc, the Gini index is 1−∑cπc2: zero when the node contains one class, large when the classes are mixed. Take ten samples, five normal and five of a fault, and a temperature that exceeds 160 in four of the faulty samples and in none of the normal ones. Before the split the Gini index is 1−0.52−0.52=0.5. The test at 160 sends four faulty samples to one side, with index 0, and five normal and one faulty sample to the other, with index 1−(5∕6)2−(1∕6)2=0.28; the weighted average is 0.17. The tree compares this gain with that of every other variable and threshold, takes the best one, and repeats the search in each of the two parts. The limit at 160 was not set by a percentile of normal data but chosen because it is where the fault becomes distinguishable (algorithm [5.1]).

![Algorithm\special {t4ht^+}](https://complexsystemsintelligence.github.io/alarmkit/book/main_web3x.svg)

The input of the tree matters. Training on every sample of the process data gives a large, unstable tree, because during a fault some variables are already abnormal and others not yet. The thesis therefore trains on the extrema: every fault occurrence becomes one sample with the maxima and minima of all variables over a horizon after the onset, and normal operation contributes windows of the same length. Online, the extrema over a sliding window of the same length feed the tree.

AlarmLimitTree(max_depth=5, min_samples_leaf=1, max_leaf_nodes=None, criterion="gini", class_weight=None, normal_label=0)

max_depth: the longest rule, and the most alarms an operator must combine to name a fault; five or six is the limit of what can be read. min_samples_leaf: the fewest fault occurrences a rule may rest on; raise it when faults are rare. class_weight="balanced" when normal samples outnumber the faults. After fit: alarm_limits_ lists the limits with the number of training samples behind each, n_alarms_ their number, tree_ the underlying scikit-learn tree; identify(X, window) runs the tree online.

The horizon h is the main design choice. A short horizon gives limits that respond to the first symptoms and identify fast faults early; slow faults are then invisible. A long horizon sees every fault but places the limits at the extremes reached late in the fault, when the operator has less time left.

```
S, y = extrema_dataset(res.X, res.labels.to_numpy(), horizon=120, normal_window=120,   # 10 min after onset
                      normal_samples=600)
tree = ak.AlarmLimitTree(max_depth=6, min_samples_leaf=2, random_state=0)
print("10-fold CV accuracy:", cross_val_score(tree, S, y, cv=10).mean().round(3))
tree.fit(S, y)
print(tree.n_alarms_, "alarms are needed:")
print(tree.alarm_limits_[["variable", "condition", "limit", "samples"]].round(2).to_string(index=False))

```

Example 04_design/plot_02_decision_tree_limits:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_02_decision_tree_limits.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/04_design/plot_02_decision_tree_limits.ipynb)

On four weeks of the benchmark plant, a tree of depth six classifies the extrema of the first ten minutes after each onset with 92 percent ten-fold cross-validated accuracy, using seventeen limits on ten variables (fig. [5.3]). The two slowly developing faults, the fouling of the reboiler and of the cooler, are hardly visible in ten minutes and are classified as normal; most of the remaining faults are recognised with few errors. The table of limits deserves as much attention as the accuracy. The first split, the reactor temperature at 161.0, coincides with the configured high limit of 161.03, which confirms that limit from the side of the faults. The coolant supply temperature appears four times with thresholds between 38.9 and 46.1: one variable needs a low, a lower and a high alarm to separate three faults. Sixteen of the twenty-six measured variables do not appear at all; for the identification of these eleven faults they need no alarm.

![Figure 5.3](https://complexsystemsintelligence.github.io/alarmkit/book/figures/04_design/plot_02_decision_tree_limits_1.png)

Figure 5.3. The upper three levels of the decision tree trained on the extrema of the first ten minutes after the faults. Every split is an alarm limit; every path from the root is an alarm-based rule that identifies a fault.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/04_design/plot_02_decision_tree_limits.ipynb)[Example `plot_02_decision_tree_limits.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_02_decision_tree_limits.html)

The online test runs the tree on the sliding-window extrema of a fortnight it has never seen.

```
test = ak.datasets.load_plant(days=14, random_state=7)          # an unseen fortnight
pred = tree.identify(test.X, window=120)
truth = test.labels.to_numpy()
fault_mask = truth != 0
# normal operation: no fault in the current window nor in the 30 minutes before it
quiet = test.labels.ne(0).rolling(480, min_periods=1).max().to_numpy() == 0
print("sample-wise accuracy during faults:", round(accuracy_score(truth[fault_mask], pred[fault_mask]), 3))
print("false identification in normal operation:", round(float(np.mean(pred[quiet] != 0)), 3))
# per fault occurrence: the first class the tree names after the onset, and when
rows = 
for _, f in test.faults.iterrows():
    i0, i1 = test.X.index.get_indexer([f["start"], f["end"]], method="nearest")
    hit = np.flatnonzero(pred[i0:i1 + 120] != 0)
    rows.append((f["fault_id"], pred[i0 + hit[0]] if len(hit) else 0, hit[0] * test.info["dt"] if len(hit) else np.nan))
first = np.array(rows, dtype=float)
print("occurrences identified correctly:", round(float(np.mean(first[:, 0] == first[:, 1])), 3),
      " median delay:", np.nanmedian(first[:, 2]), "s")

```

Example 04_design/plot_02_decision_tree_limits:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_02_decision_tree_limits.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/04_design/plot_02_decision_tree_limits.ipynb)

In normal operation the tree names a fault in only 0.4 percent of the samples. During the faults the sample-wise accuracy is only 37 percent, because every fault starts before its symptoms reach the limits; per fault occurrence, the first class that the tree names is the right one in 63 percent of the cases, after a median of three and a half minutes (fig. [5.4]). The confusions are physically sensible: the faults that disturb the reactor temperature are mistaken for each other, and the slow fouling faults are found late or not at all.

![Figure 5.4](https://complexsystemsintelligence.github.io/alarmkit/book/figures/04_design/plot_02_decision_tree_limits_2.png)

Figure 5.4. Online fault identification by the alarm-design tree on an unseen fortnight: the true fault of each occurrence against the first class the tree named.

### 5.3 Multivariate and state-based alarms

Univariate limits handle two situations badly. When variables are coupled, the normal operating region is not a box, and a fault may move the process out of it without any single variable crossing its limit. A multivariate alarm on the principal components of normal data, Hotelling’s T2 in the model space and the squared prediction error Q in the residual space, watches the correlation structure as well [[36]]. Let 𝐱 be a scaled sample, 𝐏 the loadings of the first k principal components of normal data and Λ the diagonal matrix of their variances. The scores are 𝐭=𝐏𝖳𝐱, and

| T2=𝐭𝖳Λ−1𝐭,Q=‖𝐱−𝐏𝐭‖2. | (5.3) |
|---|---|

T2 is the distance of the sample from the centre of normal operation, measured along the directions in which the plant normally moves; it is large when the usual pattern of variation is exaggerated, as in a large load change. Q is the distance from the model plane; it is large when the pattern itself is broken, for example when a temperature rises without the pressure that always accompanied it. Sensor faults and local equipment faults appear in Q first. Two alarms replace dozens, and the contributions of the variables to the statistic tell the operator where to look.

PCAAlarm fits the model on normal operation, sets the control limits of both statistics at a chosen confidence, and returns the annunciations of the two alarms with delay-timers if needed.

PCAAlarm(n_components=0.9, alpha=0.99)

n_components: number of components, or the share of variance to keep; too few components move normal variation into Q and raise false alarms, too many hide faults in the model. alpha: confidence level of the control limits; the false alarm rate on normal data is about 1−α per statistic if the training data cover all normal operation. After fit: k_, t2_limit_, q_limit_; statistics(X) returns both statistics, predict(X) the alarm.

```
train = X[(lab == 0) & (X.index < "2025-03-10")]
pca = ak.PCAAlarm(n_components=0.9, alpha=0.995).fit(train)
test = X[X.index >= "2025-03-10"]
alarm = pca.predict(test)
tl = lab[test.index].to_numpy()
print(pca.k_, "components; FAR", round(alarm[tl == 0].mean(), 3), " detection in faults", round(alarm[tl != 0].mean(), 3))

```

Example 04_design/plot_03_multivariate_and_modes:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_03_multivariate_and_modes.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/04_design/plot_03_multivariate_and_modes.ipynb)

On the benchmark plant the two statistics raise an alarm in 65 percent of the faulty samples and in 7 percent of the normal ones (fig. [5.5]). The false alarms come mostly from operating modes that the model has seen rarely, which leads to the second situation.

![Figure 5.5](https://complexsystemsintelligence.github.io/alarmkit/book/figures/04_design/plot_03_multivariate_and_modes_1.png)

Figure 5.5. Hotelling’sT2and theQstatistic of the benchmark plant over two days, with their control limits (dashed) and the faults (shaded).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/04_design/plot_03_multivariate_and_modes.ipynb)[Example `plot_03_multivariate_and_modes.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_03_multivariate_and_modes.html)

When the plant changes its operating point, fixed limits that were set for one mode raise alarms that are normal for the new one; when the limits are widened to cover all modes, they miss the faults within each mode. State-based alarming moves the limits with the mode [[37]]. ModeBasedLimits places the limits at quantiles of the normal data of each mode and applies the limits of the current mode.

```
cols = ["FT.F", "MX.F", "FT.L", "R.L"]
normal = (lab == 0).to_numpy()
mb = ak.ModeBasedLimits(quantile=0.9995, margin=0.3).fit(X.loc[normal, cols], res.modes[normal])
fixed = res.log.filter(tags=cols)
state_based = mb.apply(X[cols], res.modes)
print("fixed limits:", len(fixed.alarms_only()), "annunciations;  mode-based:", len(state_based))
print(fixed.to_frame()["alarm"].value_counts().head(4).to_dict())
print(state_based.to_frame()["alarm"].value_counts().head(4).to_dict())

```

Example 04_design/plot_03_multivariate_and_modes:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_03_multivariate_and_modes.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/04_design/plot_03_multivariate_and_modes.ipynb)

For the four throughput-sensitive variables of the feed tank and the mixer, the fixed limits raised 9,869 annunciations in four weeks, almost all of them at mode changes; the mode-based limits raise 21, which belong to the faults of the feed valve. This is the configuration that the benchmark plant uses with state_based=True.

### 5.4 Choosing a design method

The methods of this chapter answer different questions and need different data (table [5.1]). The analysis of a single limit is the tool of rationalisation: one alarm is on the table, and the team wants to know what a change of its limit, deadband or delay would cost. It needs samples of the variable in normal operation and in the abnormal condition the alarm is meant to detect. The decision tree is the tool of identification: it looks at all variables and all faults together and proposes which variables to alarm. It needs labelled occurrences of the faults, which in practice means a dynamic simulator or a well-kept incident history. The multivariate alarm needs only normal data and detects what nobody anticipated, but it does not say what the problem is. Mode-based limits need the operating mode as a signal and are the remedy wherever the bad-actor list shows high and low alarms of the same variable.

Whatever the method, its output is a proposal. A limit found by an algorithm must still leave the operator the time to respond, must have a defined response, and must pass the rationalisation of section [10.6](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#the-rationalisation-worksheet).

Table 5.1. The design methods of this chapter: the data they need, what they return, and when to choose them.

| Method | Needs | Returns | Choose when |
|---|---|---|---|
| roc_table, optimal_limit | normal and abnormal samples of one variable | FAR and MAR for every limit | reviewing one existing limit |
| design_alarm (Markov) | the same | FAR, MAR and delay for limits, deadbands and timers | adding a deadband or timer to one alarm |
| filter_signal | the same | a smoothed signal | the nuisance is measurement noise |
| AlarmLimitTree | process data with labelled fault occurrences | variables to alarm, limits, a readable identification rule | designing the alarms of a unit for a list of known faults |
| PCAAlarm | normal process data | two alarms onT2andQ | coupled variables; faults not known in advance |
| ModeBasedLimits | normal data with the operating mode | limits per mode | alarms that follow throughput or grade changes |

In a nutshell: Designing alarms

- False alarm rate, missed alarm rate and detection delay are the three objectives of alarm design; the Markov analysis computes them for any limit, deadband and delay-timer.
- A decision tree trained on the extrema after the faults chooses the variables to alarm and their limits in one step and turns the alarms into an interpretable fault-identification rule.
- Multivariate alarms watch the correlation of the variables; mode-based limits follow the operating point and remove the alarms that a change of mode would raise.
