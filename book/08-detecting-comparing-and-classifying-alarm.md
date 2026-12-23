# 8 Detecting, comparing and classifying alarm floods

> In an alarm flood the operator receives more alarms than can be read, and the alarm system fails when it is most needed.

Source: https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html

## Chapter 8
Detecting, comparing and classifying alarm floods

In an alarm flood the operator receives more alarms than can be read, and the alarm system fails when it is most needed. This chapter detects floods, compares them by local sequence alignment, clusters the floods of a history into recurring types with a common pattern, and classifies a new flood, from its first alarms and with a way to say that it is of a type never seen before.

| Lifecycle stage | Monitoring and assessment (H): flood statistics; operation (F): support of the operator during a flood; rationalisation (C) of the alarms that make up the recurring floods |
|---|---|
| The standards ask | Alarm floods occur in less than one percent of the time; recurring floods are analysed and designed out; the operator is able to recognise the situation during an upset |
| Question | When was the operator flooded, which floods are the same situation returning, and which known situation does the flood that is building up now resemble? |
| Input | Cleaned alarm log; for supervised classification, floods labelled with their root cause |
| Result | List of floods with size and first alarm; recurring flood types with their common alarm pattern; a classifier that names the type of a new flood from its first alarms, or reports it as unknown |

### 8.1 What a flood is and why it is analysed as a whole

The earlier chapters treated the alarm system alarm by alarm and pair by pair. A flood has to be treated as a whole. During a flood the operator cannot read the alarms one by one; investigations of major accidents report hundreds of alarms in the minutes that mattered, and operators who stopped looking at the alarm list [[2], [7]]. What the operator needs in this situation is recognition: an answer to whether this has been seen before, what it was, and what was done. In the terms of section [1.3](https://complexsystemsintelligence.github.io/alarmkit/book/01-alarm-management-as-a-data.html#the-operator-in-the-loop), a flood destroys perception and comprehension at once, and the methods of this chapter try to restore comprehension from the pattern of the alarms where perception of the single alarms is no longer possible.

Three questions structure the work, and each has its method. Detection finds the floods in the log and is a matter of definition. Comparison needs a measure of how similar two floods are, and the choice of this measure, set against sequence, is the central decision of the chapter. Grouping and recognition, clustering the floods of the past and classifying the flood of the present, are standard machine learning once the similarity is defined.

### 8.2 Detecting floods

ISA-18.2 and EEMUA 191 define a flood by the alarm rate: it starts when more than ten alarms are annunciated in ten minutes for one operator and ends when the rate falls below five [[2], [5]]. detect_floods implements this definition with a trailing window evaluated on a fine time grid, so a flood is not cut by the boundaries of fixed ten-minute intervals, and it reports the first alarm of every flood. The second threshold gives the definition hysteresis, for the same reason a deadband is given to an alarm: without it a rate that hovers around ten would produce a series of short floods. flood_episodes turns each flood into an episode: the sequence of the alarms it contains, optionally with every alarm only at its first occurrence, and labelled with the fault that was active. Keeping only first occurrences is the usual choice for comparison, because the repetitions of a chattering alarm say nothing about the cause and would dominate every similarity.

detect_floods(log, threshold=10, window="10min", end_threshold=None, resolution="1min")

threshold, window: a flood starts when the number of annunciations in the trailing window reaches threshold; the defaults are those of the standards, for one operator, so the log of a console with several operators should be divided by operator position first. end_threshold: the rate below which the flood ends, half of the threshold by default. resolution: the time grid on which the trailing window is evaluated. Returns one row per flood with its start, end, number of annunciations (n_alarms), number of different alarms (n_unique), peak rate and first alarm.

```
floods = ak.detect_floods(log, threshold=10, window="10min")
print(len(floods), "floods;", floods[["n_alarms", "n_unique", "peak"]].describe().loc[["mean", "max"]].round(1))
eps = ak.flood_episodes(log, floods, label="fault_id", unique=True)
print(eps)
print(eps.to_log().to_frame().groupby("label").size().rename("alarms per label").head(12).to_dict())

```

Example 07_floods/plot_01_flood_detection:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_01_flood_detection.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/07_floods/plot_01_flood_detection.ipynb)

After the chattering filter, four weeks of the benchmark plant contain 100 floods. An average flood contains forty annunciations of nine different alarms, the largest more than three hundred, and the peak rate reaches 33 alarms in ten minutes (fig. [8.1]). Most floods have a fault behind them; the rest are caused by large changes of throughput, which move many variables at once. A flood of the second kind is a design problem for state-based alarming (section [5.3](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#multivariate-and-statebased-alarms)), a flood of the first kind a diagnostic problem for the methods below. The table of floods is itself a result for the monitoring report: the share of time in flood is a key indicator of chapter [3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#measuring-alarmsystem-performance), and the list of first alarms shows where the floods enter the alarm system.

![Figure 8.1](https://complexsystemsintelligence.github.io/alarmkit/book/figures/07_floods/plot_01_flood_detection_1.png)

Figure 8.1. Alarm rate in three days of the benchmark plant. Shaded intervals are the detected floods.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/07_floods/plot_01_flood_detection.ipynb)[Example `plot_01_flood_detection.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_01_flood_detection.html)

### 8.3 Measuring the similarity of two floods

Two floods caused by the same fault raise similar alarms in a similar order, but rarely the same ones in exactly the same order: an alarm may be missing because the variable stayed just inside its limit, another may be inserted by an unrelated disturbance, and two alarms raised almost together may swap. A similarity measure for floods must tolerate these differences, and the measures differ in what else they ignore.

The simplest measure ignores the order altogether. The Jaccard similarity of two floods is the number of alarms they share divided by the number of alarms that occur in at least one of them. The frequency-weighted variant of Ahmed et al. describes each flood by the counts of its alarms, weights every alarm by the logarithm of the inverse of the share of floods it occurs in, and takes the cosine of the angle between the weighted vectors [[50]]. The weighting comes from text retrieval, where a word that occurs in every document says nothing about any of them; an alarm that takes part in every flood is such a word.

Cheng, Izadi and Chen compared the sequences themselves, with the Smith–Waterman local alignment of bioinformatics [[51]]. An alignment writes two sequences under each other and may leave gaps in either. Every matched pair of equal alarms earns a score μ>0, every pair of different alarms costs a mismatch penalty, and every gap costs δ. The score of the best alignment of any two segments of the sequences is found by dynamic programming. Let Hij be the best score of an alignment that ends at alarm i of the first flood and alarm j of the second. Then

| Hij=max(0,Hi−1,j−1+s(ai,bj),Hi−1,j−δ,Hi,j−1−δ),Hi0=H0j=0, | (8.1) |
|---|---|

where the three non-zero options continue the alignment by a pair, by a gap in the second sequence and by a gap in the first. The zero makes the alignment local: a stretch that would bring the score below zero is dropped, and the alignment starts afresh. This is what makes the method fit floods, which share a core but begin and end differently. The largest entry of the matrix is the score, and tracing back from it the choices that produced it gives the matched pairs (algorithm [8.1]).

A small case shows the mechanics. Let the first flood be (a,b,c,d) and the second (x,a,c,d), with μ=1, a mismatch penalty of 0.6 and δ=0.4, the defaults of the package (table [8.1]). The alarm a matches at once and gives 1. The alarm b of the first flood has no partner; skipping it costs 0.4 and leaves 0.6. Then c matches, 1.6, and d matches, 2.6. The alignment pairs three alarms and leaves one gap, and the leading x of the second flood costs nothing, because the alignment is local. The normalised similarity divides the score by the length of the shorter flood, here 2.6∕4=0.65; the Jaccard similarity of the same floods is 3∕5=0.6. The two measures part when the order differs: the floods (a,b,c,d) and (d,c,b,a) have a Jaccard similarity of one and an alignment similarity of 0.25.

Table 8.1. The matrix Hof the local alignment of the floods (a,b,c,d), in the rows, and (x,a,c,d), in the columns. The entries in bold are the path of the best alignment.

|  |  | x | a | c | d |
|---|---|---|---|---|---|
|  | 0 | 0 | 0 | 0 | 0 |
| a | 0 | 0 | 1.0 | 0.6 | 0.2 |
| b | 0 | 0 | 0.6 | 0.4 | 0 |
| c | 0 | 0 | 0.2 | 1.6 | 1.2 |
| d | 0 | 0 | 0 | 1.2 | 2.6 |

![Algorithm\special {t4ht^+}](https://complexsystemsintelligence.github.io/alarmkit/book/main_web6x.svg)

The three scores decide what counts as similar. A small gap penalty lets the alignment jump over inserted alarms and suits plants in which unrelated alarms mix into every flood; a mismatch penalty larger than twice the gap penalty, as in the defaults, makes the algorithm prefer two gaps to pairing different alarms, which is right for alarms, where a mismatch has no meaning of partial similarity. The time-weighted variant multiplies the match score by exp⁡(−|ti−tj|∕τ), where ti and tj are the times of the two alarms since the start of their floods, so that the same alarm counts fully only if it arrives at a similar stage [[51]]. It distinguishes faults that raise the same alarms at different speeds, and it separates floods of the same fault when the speed varies with the size of the disturbance.

similarity_matrix(X, Y=None, method="sw", time_scale=300.0, max_len=60, match=1.0, mismatch=-0.6, gap=-0.4)

method: "jaccard" (sets of alarms), "tfidf" (frequency-weighted counts), "sw" (alignment, normalised by the shorter flood) or "tsw" (time-weighted alignment). time_scale: the constant τ in seconds. max_len: floods are cut to their first alarms; the beginning carries most of the information about the cause, and the cost of the alignment grows with the product of the lengths. smith_waterman(a, b) returns the score of one pair and align(a, b) the score with the matched pairs.

```
same = [i for i, e in enumerate(eps) if e.label == 3]
a, b = eps[same[0]].states, eps[same[1]].states
score, pairs = ak.floods.align(a, b)
print("fault 3 floods:", a, b, sep="\n")
print("alignment score", score, "normalised similarity", round(score / min(len(a), len(b)), 2))

```

Example 07_floods/plot_01_flood_detection:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_01_flood_detection.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/07_floods/plot_01_flood_detection.ipynb)

Two floods of the stuck coolant valve share the reactor temperature, pressure and composition alarms and the cooler and separator temperature alarms, but the second starts with alarms of the compressor and the column that the first does not have (fig. [8.2]). The alignment skips them, matches the common core in the right order and gives a normalised similarity of 0.44.

![Figure 8.2](https://complexsystemsintelligence.github.io/alarmkit/book/figures/07_floods/plot_01_flood_detection_2.png)

Figure 8.2. Smith–Waterman alignment of two floods caused by the stuck reactor coolant valve. Lines connect the matched alarms.

### 8.4 Clustering floods into recurring types

A history of floods contains a few recurring types. Finding them gives the alarm engineer a list of situations to address, from the most frequent down, and gives the operator a library of known floods. FloodClusterer computes the pairwise similarity of the floods with one of the four measures and clusters them hierarchically, as section [6.1](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#similarity-of-alarm-activity) did with alarms: every flood starts as its own cluster, the two most similar clusters are merged again and again, and the tree is cut where the average similarity of the merged clusters would fall below a threshold. The pattern of each cluster is the sequence of alarms that most of its members share, in their typical order [[52]]: every member is aligned with the medoid, the member most similar to all the others, and the alarms of the medoid that are matched in at least half of the members form the pattern.

FloodClusterer(method="sw", n_clusters=None, distance_threshold=0.6, linkage="average", time_scale=300.0, max_len=60)

method: the similarity. distance_threshold: the tree is cut at this distance, one minus the similarity; a larger value gives fewer and looser clusters. n_clusters: a fixed number of clusters instead of the threshold. After fit: labels_, similarity_, linkage_ for the dendrogram, and patterns_, the common pattern of every cluster. consensus_pattern(episodes, min_fraction=0.5) computes the pattern of any group of floods.

```
for method in ("jaccard", "sw", "tsw"):
    fc = ak.FloodClusterer(method=method, distance_threshold=0.6).fit(eps)
    print(f"{method:8s} clusters={len(set(fc.labels_)):3d}  ARI={adjusted_rand_score(eps.labels, fc.labels_):.2f}")
fc = ak.FloodClusterer(method="sw", distance_threshold=0.6).fit(eps)
for c, pat in list(fc.patterns_.items())[:5]:
    members = [eps.labels[i] for i in range(len(eps)) if fc.labels_[i] == c]
    print(c, "faults", sorted({int(m) for m in members}), "pattern", pat)

```

Example 07_floods/plot_02_flood_clustering:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_02_flood_clustering.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/07_floods/plot_02_flood_clustering.ipynb)

On the 83 floods that have a fault behind them the three similarities give different clusterings (fig. [8.3]). Compared with the faults behind the floods, the Jaccard similarity reaches an adjusted Rand index of 0.87, the Smith–Waterman similarity 0.73, and the time-weighted similarity only 0.25, because it splits floods of the same fault that unfold at different speeds into 49 small clusters. In this plant the faults raise distinctive sets of alarms and the order adds little; where several faults raise the same alarms in a different order, as in the plants studied by Lai et al., alignment is the better choice. In a plant the causes are not known, and the agreement cannot be computed; the clustering is then judged by its patterns, and the threshold is set so that each cluster has a pattern the process engineers recognise as one situation. The cluster patterns are readable descriptions: the compressor trip appears as its low suction pressure, low recycle flow and low motor current alarms, the reflux pump trip as the condenser, column and decanter alarms it raises.

Frequent itemsets give a view of the floods that needs no clustering: the sets of alarms that occur together in many floods [[53]].

```
sets = ak.floods.flood_itemsets(eps, min_support=0.15, max_size=4)
print(sets[sets["size"] >= 3].head(6).to_string(index=False))

```

Example 07_floods/plot_02_flood_clustering:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_02_flood_clustering.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/07_floods/plot_02_flood_clustering.ipynb)

The high separator level, the high and low column bottom levels and the low decanter level occur together in a quarter of all floods: the level wave of a feed disturbance, already met among the suppression rules, is the most common ingredient of the floods of this plant.

![Figure 8.3](https://complexsystemsintelligence.github.io/alarmkit/book/figures/07_floods/plot_02_flood_clustering_1.png)

Figure 8.3. Smith–Waterman similarity of the 83 fault-related floods (left) and the dendrogram of their clustering (right).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/07_floods/plot_02_flood_clustering.ipynb)[Example `plot_02_flood_clustering.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_02_flood_clustering.html)

### 8.5 Classifying a new flood early

Once the types are known, a new flood can be classified by its nearest neighbours in the library. FloodClassifier is a scikit-learn classifier on episodes with the same four similarities. It finds the k most similar floods of the library and returns the label most of them carry. The method needs no training beyond storing the library, it works with a handful of examples per class, and its answer comes with its justification: the past floods it was based on can be shown to the operator, with their dates and with what was done.

FloodClassifier(method="sw", n_neighbors=3, unknown_threshold=None, time_scale=300.0, max_len=60)

n_neighbors: the number of neighbours that vote; one when the library has only a few floods per class. unknown_threshold: when the best similarity is below this value the flood is reported as "unknown". fit(episodes, labels), predict, predict_proba and score follow scikit-learn; kneighbors returns the most similar floods of the library. EarlyFloodClassifier(classifier) wraps a classifier, cuts the floods to their first alarms and reports with accuracy_curve the accuracy as a function of the number of alarms seen.

The operator gains most if the class is known early, while the flood is still building up; EarlyFloodClassifier classifies the flood from its first k alarms and reports the accuracy as a function of k [[54]].

```
for method in ("jaccard", "tfidf", "sw", "tsw"):
    clf = ak.FloodClassifier(method=method, n_neighbors=1).fit(train, train.labels)
    print(f"{method:8s} accuracy {clf.score(test, test.labels):.2f}")

```

Example 07_floods/plot_03_flood_classification:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_03_flood_classification.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/07_floods/plot_03_flood_classification.ipynb)

With the whole flood, one nearest neighbour on the Jaccard similarity names the right fault in 90 percent of the test floods, the cosine similarity of the frequency-weighted alarm counts of Ahmed et al. [[50]] in 88, alignment in 72 and the time-weighted alignment in 76 percent. With the alignment similarity the first alarm alone gives 38 percent, three alarms 74 percent, and six alarms 78 percent; more alarms do not help, because floods of different faults become more similar as they spread. The Jaccard similarity is useless with one alarm but overtakes alignment after four alarms and settles above 85 percent (fig. [8.4]). The first few alarms carry most of the diagnostic information, which is good news for the operator.

![Figure 8.4](https://complexsystemsintelligence.github.io/alarmkit/book/figures/07_floods/plot_03_flood_classification_1.png)

Figure 8.4. Accuracy of the nearest-neighbour classification of floods from their first alarms, with the Jaccard and the Smith–Waterman similarity.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/07_floods/plot_03_flood_classification.ipynb)[Example `plot_03_flood_classification.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_03_flood_classification.html)

A classifier trained on a history knows only the faults of that history. A new flood whose nearest neighbour is far away should be reported as unknown rather than forced into a known class. With unknown_threshold, the classifier reports every flood whose best similarity stays below the threshold as unknown, and the threshold sets the balance between the two errors.

```
curves = {}
for method in ("jaccard", "sw"):
    early = ak.EarlyFloodClassifier(ak.FloodClassifier(method=method, n_neighbors=1)).fit(train, train.labels)
    curves[method] = early.accuracy_curve(test, test.labels, n_alarms=[1, 2, 3, 4, 6, 8, 12, 20])
print(curves["sw"].round(2).to_string(index=False))
held_out = 3                                         # pretend fault 3 was never seen
known = train.filter(mask=[e.label != held_out for e in train])
is_new = np.array([e.label == held_out for e in test])
for thr in (0.4, 0.5, 0.6, 0.7):
    clf = ak.FloodClassifier(method="jaccard", n_neighbors=1, unknown_threshold=thr)
    pred = clf.fit(known, known.labels).predict(test)
    new, old = np.mean(pred[is_new] == "unknown"), np.mean(pred[~is_new] == "unknown")
    print(f"threshold {thr}: new fault flagged unknown {new:.2f}, known floods flagged unknown {old:.2f}")

```

Example 07_floods/plot_03_flood_classification:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_03_flood_classification.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/07_floods/plot_03_flood_classification.ipynb)

When the floods of the stuck coolant valve are removed from the library, a Jaccard similarity threshold of 0.4 flags 71 percent of the floods of this fault as unknown and 9 percent of the known floods; at 0.5 every flood of the new fault is flagged, but so are a quarter of the known ones. A false unknown costs the operator little, since the flood is simply handled without a suggestion, so the higher threshold is the safer setting.

The nearest-neighbour classifiers of this chapter are transparent and need few examples. Classifiers that learn the representation of the flood, such as the convolutional-kernel method of Manca et al. [[55]], are a recent alternative developed on the public Tennessee-Eastman floods [[20]]; they are outside the scope of the package, but its readers of the public data sets make a comparison on the same data possible.

### 8.6 Choosing a similarity and reading the result

The four similarities form a ladder of what they take into account (table [8.2]), and more is not better. The benchmark plant showed it: its faults raise different sets of alarms, the sets are enough, and the order and the timing add noise where they vary between occurrences of the same fault. Alignment earns its cost where different causes raise largely the same alarms, in a compact unit with few measurements or within one section of a plant, and where the first alarms must decide before the sets have filled up. A sound procedure is to compute the set-based and the alignment similarity on the same labelled floods and to compare their accuracy as in section [8.5]; where no labels exist, to compare how recognisable the cluster patterns are.

The results of this chapter are read by two audiences. The alarm engineer reads the clusters as a list of work: the largest cluster is the flood that returns most often, its pattern names the alarms to rationalise or to suppress with the rules of chapter [7](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#mining-temporal-patterns-and-suppressing-predictable-alarms), and its first alarms show where a first-out indication helps. The operator reads the classifier, and for the operator its errors are not symmetric. A wrong name given with confidence leads astray; no name leaves the operator where the alarm list alone would have left them. This is why the unknown threshold matters more than the last percent of accuracy, and why the classifier should show its neighbours and not only its verdict.

Floods are also the place where the limits of alarm data are met. A flood whose cause raises no distinctive alarm cannot be named from alarms, however good the similarity; the faults of section [7.5](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#characterising-faults-by-their-alarm-patterns) with few and uncertain sequences are of this kind, and chapter [10](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#supporting-the-operator) adds the process measurements for them.

Table 8.2. The similarity measures of floods: what they use, what they ignore, and when to choose them.

| Method | Uses | Ignores | Choose when |
|---|---|---|---|
| "jaccard" | which alarms occurred | counts, order, timing | causes raise different alarms; robust default; first choice for clustering |
| "tfidf" | counts, weighted by rarity | order, timing | a few alarms take part in almost every flood |
| "sw" | order of first occurrences | timing | causes share alarms but differ in order; classification from the first alarms |
| "tsw" | order and time since the start | nothing | the speed of the upset distinguishes the causes and is reproducible |
