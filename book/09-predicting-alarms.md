# 9 Predicting alarms

> An operator who knows what comes next can act before it comes. This chapter predicts alarms in three ways: the next alarm of a running sequence from the history of sequences, the further progression of the sequence as a whole…

Source: https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html

## Chapter 9
Predicting alarms

An operator who knows what comes next can act before it comes. This chapter predicts alarms in three ways: the next alarm of a running sequence from the history of sequences, the further progression of the sequence as a whole scenario or as a tree of scenarios, and the risk of an alarm from the process measurements before any alarm is raised. The second half of the chapter is devoted to the recurrent network that reads alarm sequences: how it represents alarms, how its memory cell works, how it is trained, how its results are read, and when it is worth choosing over simpler models.

| Lifecycle stage | Operation (F): decision support beyond the alarm list; detailed design (D): predictive and advanced alarming |
|---|---|
| The standards ask | The operator has enough time to respond; every alarm, including a predictive one, is rationalised and has a defined response |
| Question | What will happen next: which alarm, which scenario, with what probability, and how long before it happens can it be known? |
| Input | Alarm and event sequences of past episodes; for predictive alarms, the process measurements; for classification, sequences labelled with their cause |
| Result | A short list of probable next events; a tree of probable scenarios; an early warning with a lead time; the probable cause of a running sequence |

### 9.1 What can be predicted, and how a prediction is judged

Prediction serves the third level of situation awareness of section [1.3](https://complexsystemsintelligence.github.io/alarmkit/book/01-alarm-management-as-a-data.html#the-operator-in-the-loop), the projection of the present state into the near future. Four prediction problems recur in alarm management, and they differ in what is known and what is asked. The first asks for the next event of a sequence that is unfolding; the second for its continuation over several steps. Both learn from past sequences only. The third asks whether an alarm will be raised within a given time and learns from the process measurements, so it can warn before the first alarm. The fourth does not predict an event but a label: the fault behind the sequence, which is prediction in the sense that the label is asked for while the sequence is still short. The recurrent network of this chapter was proposed for the fourth problem and is used for the first as well.

Every predictor of this chapter returns probabilities, and three rules apply to judging them. The data are split in time, the model is trained on the earlier part and tested on the later part; a random split would let the model see the future of the plant. The accuracy is compared with what a trivial predictor achieves, always the most frequent event or the most frequent fault, because with hundreds of possible events an accuracy of 30 percent may be an achievement and with two classes an accuracy of 90 percent may be none. And since the operator can be shown a short list, the top-k accuracy, the share of cases in which the true event is among the k most probable ones, is as relevant as the share of exact hits.

### 9.2 The next alarm of a sequence

The simplest predictor of the next alarm counts what followed the last few alarms in the past. A Markov model of order m assumes that the next event depends only on the last m events, and estimates

| P(st+1=s∣st−m+1,…,st)=N(st−m+1,…,st,s)N(st−m+1,…,st) | (9.1) |
|---|---|

from the number of times N(⋅) the sequences of events occurred one after the other in the training data. The order is a trade-off. A long context is specific but rare, and an estimate from three occurrences is not to be trusted; a short one is frequent but vague. NextAlarmPredictor does not choose: it starts from the overall frequencies of the events, p0, and for n=1,…,m mixes in the estimate qn of the context of the last n events whenever this context was seen in training,

| pn=λpn−1+(1−λ)qn, | (9.2) |
|---|---|

so that the longest known context has the largest weight and an unseen context falls back on the shorter ones. The result is a variable-order model.

Four short training sequences show the computation: (a,b,c), (a,b,d), (a,b,c) and (x,b,d). Among the events that follow something, b occurs four times and c and d twice each, so p0=(0.5,0.25,0.25) for (b,c,d). After b, c and d follow twice each, q1=(0,0.5,0.5). After (a,b), c follows twice and d once, q2=(0,0.67,0.33). For the running sequence (a,b) and λ=0.4 the model gives p1=(0.2,0.4,0.4) and p2=(0.08,0.56,0.36): c is the most probable next event, d is a serious second, and the small remaining probability of b is the price of never ruling anything out. For the running sequence (x,b) the same computation gives d a probability of 0.76. The first-order model could not tell the two situations apart.

NextAlarmPredictor(max_order=3, backoff=0.4, dedupe=False)

max_order: the longest context m. backoff: the weight λ of the shorter contexts; zero trusts the longest known context alone. dedupe: ignore immediate repetitions of the same alarm, which would otherwise make “the same alarm again” the best prediction after every chattering alarm. fit takes sequences, or pairs of running sequences and next events from next_event_dataset; predict_proba returns the distribution of the next event, top(prefix, k) the k most probable events. top_k_accuracy scores any model that has predict_proba.

Bántay et al. proposed a predictor that needs no probabilistic model at all [[48]]. The log is compressed into a library of characteristic sequences (section [7.8](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#compressing-alarm-traces-into-a-grammar)), the running sequence is aligned to the library with the alignment of section [8.3](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#measuring-the-similarity-of-two-floods), and the alarms that follow the aligned position in the best matches are the predicted progression, several steps ahead. On four months of a delayed-coker plant the original method, built on minimum-description-length compression and global alignment, predicted correctly in 43 percent of its predictions, in less than a second each [[56]]. The implementation of the package, ProgressionPredictor, keeps the idea in a lighter form: the library holds the distinct episodes after the removal of repetitions, and a local alignment is anchored at the last observed alarm. Where the Markov model answers with a distribution, this predictor answers with precedents: the past episodes that began like the present one, and how they went on.

ProgressionPredictor(n_matches=5, horizon=5, match=1.0, mismatch=-0.6, gap=-0.4, max_prefix=10)

n_matches: the number of best-matching library episodes whose continuations are combined. horizon: the number of steps predicted. max_prefix: only the last events of the running sequence are aligned. The scores are those of the alignment. continuation(prefix) returns the expected events step by step with the share of the matches that support them.

```
Xte, yte = next_event_dataset(test, max_prefix=10, dedupe=True)
Xtr, ytr = next_event_dataset(train, max_prefix=10, dedupe=True)
rows = 
for name, model in (("Markov order 1", ak.NextAlarmPredictor(max_order=1, dedupe=True)),
                    ("Markov order 3", ak.NextAlarmPredictor(max_order=3, dedupe=True)),
                    ("Progression", ak.ProgressionPredictor())):
    model.fit(train) if name == "Progression" else model.fit(Xtr, ytr)
    P = model.predict_proba(Xte)
    acc = {f"top{k}": top_k_accuracy(model, Xte, yte, k, proba=P) for k in (1, 3, 5)}
    rows.append({"model": name, **acc})
print(pd.DataFrame(rows).round(3).to_string(index=False))

```

Example 08_prediction/plot_01_next_alarm:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_01_next_alarm.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_01_next_alarm.ipynb)

On the alarm and action traces of the alkylation plant, with the first 70 percent of the traces for training, the first-order Markov model names the next event correctly in 31 percent of the cases, and the right event is among its three most probable candidates in half of them (fig. [9.1]). A third-order model does not do better: the traces are short, and a longer context is rarely seen often enough to be trusted. The progression predictor reaches 24 percent; its value lies in what the Markov model cannot give, a continuation over several steps that comes from concrete past episodes and can be shown to the operator as such.

```
pp = ak.ProgressionPredictor(horizon=4).fit(train)
prefix = test[5].states[:3]
print("observed:", prefix)
cont = pp.continuation(prefix)                  # alarms expected in the next steps
print(cont.groupby("step").head(2).round(2).to_string(index=False))

```

Example 08_prediction/plot_01_next_alarm:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_01_next_alarm.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_01_next_alarm.ipynb)

![Figure 9.1](https://complexsystemsintelligence.github.io/alarmkit/book/figures/08_prediction/plot_01_next_alarm_1.png)

Figure 9.1. Top-1, top-3 and top-5 accuracy of the next-event prediction on the test traces of the alkylation plant.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_01_next_alarm.ipynb)[Example `plot_01_next_alarm.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_01_next_alarm.html)

Thirty percent sounds low, but the base rate is low too: the log contains hundreds of different alarms and actions, and many traces end in an event that never occurred in the same context before. The useful output for the operator is the short list, not the single guess.

### 9.3 From the next event to scenarios

The operator is interested less in the next event than in how the situation will unfold. Dörgő and Abonyi trained a sequence-to-sequence network to continue a sequence of alarms and operator actions [[57], [58]]. Any next-event model gives such a continuation when it is rolled forward: the most probable event is appended to the sequence and the model is asked again. predict_sequence does this for every model of the package, and sequence_metrics scores the predicted continuations with the measures of Abonyi et al. [[59]]: the share of cases with at least one correctly predicted event, the share of the actual events that were predicted, and the similarity derived from the edit distance.

```
model = ak.NextAlarmPredictor(max_order=2, dedupe=True).fit(train)
cases = [ak.patterns.run_length_compress(e.states) for e in test]
cases = [c for c in cases if len(c) >= 5]
for k in (1, 2, 3):                                # events observed before the prediction
    pred = [[e for e, _ in predict_sequence(model, c[:k], horizon=3)] for c in cases]
    m = sequence_metrics(pred, [c[k:k + 3] for c in cases])
    print(k, "observed:", {key: round(v, 3) for key, v in m.items()})

```

Example 08_prediction/plot_05_event_tree:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_05_event_tree.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_05_event_tree.ipynb)

For the next three events of the alkylation traces, the rolled-forward Markov model predicts at least one of them in 61 percent of the cases and 30 percent of them on average; the edit similarity of 0.2 shows that the order is rarely right. A single predicted sequence hides how uncertain it is.

The event tree makes the uncertainty visible [[59]]. The output of the model is read as a distribution of transition probabilities; every event above a probability threshold opens a branch, the branches are expanded step by step, and the probability of a path is the product of the transition probabilities along it. event_tree builds the tree from any next-event model (algorithm [9.1]). Its two parameters decide how much of the uncertainty is shown: the number of branches per node and the probability below which a branch is not opened.

![Algorithm\special {t4ht^+}](https://complexsystemsintelligence.github.io/alarmkit/book/main_web7x.svg)

event_tree(model, prefix, depth=3, top=3, min_probability=0.05)

model: anything with predict_proba and classes_. Returns one row per node with its path, its transition probability, the probability of the whole path and a flag for leaves. predict_sequence(model, prefix, horizon) returns the single most probable continuation with the probability of each step, and sequence_metrics(predicted, actual) compares predicted and actual continuations.

```
prefix = ["A235"]
tree = event_tree(model, prefix, depth=3, top=3, min_probability=0.05)
print(tree[tree["leaf"]].sort_values("path_probability", ascending=False)
      [["path", "path_probability"]].head(6).round(3).to_string(index=False))

```

Example 08_prediction/plot_05_event_tree:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_05_event_tree.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_05_event_tree.ipynb)

After alarm A235 the most probable event is the operator action O1084, with a probability of 0.28, followed by O1085 and O1133 (fig. [9.2]). No complete path of three events has a probability above 0.03. The tree says honestly what the log supports: the first response to this alarm is fairly predictable, the rest of the scenario is not, and a display that showed only the single most probable path would claim more than is known.

![Figure 9.2](https://complexsystemsintelligence.github.io/alarmkit/book/figures/08_prediction/plot_05_event_tree_1.png)

Figure 9.2. Event tree of the continuations of alarm A235 in the alkylation plant. Every node shows the predicted event and its transition probability; the number after a leaf is the probability of the whole path.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_05_event_tree.ipynb)[Example `plot_05_event_tree.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_05_event_tree.html)

### 9.4 Predictive alarms from process data

Alarms are raised when a variable crosses its limit, but the process often drifts towards the limit long before. A classifier of the recent history of the process variables can estimate the risk that an alarm will be raised within a horizon h and warn the operator earlier [[60]]; with a dynamic simulator of the process, the same question can be answered by simulating ahead and checking whether the operating point leaves its safe region [[61]].

The data-driven version is ordinary supervised learning once the target is defined. AlarmForecaster builds it from the alarm log: the target at time t is one if one of the selected alarms activates in the interval (t,t+h] and zero otherwise. The features are statistics of every process variable over a trailing window, such as its last value, mean, spread and slope, so the classifier sees the level and the direction of the process. Samples during which the alarm is already active are excluded, since the question is whether it will start. Any probabilistic scikit-learn classifier can learn the mapping; the default is gradient boosting.

AlarmForecaster(alarms=None, horizon="10min", window=60, estimator=None, step=6, exclude_active=True)

alarms: the alarms whose activation is predicted. horizon: how far ahead; it should exceed the time the operator needs to act, and it cannot usefully exceed the time over which the process announces the alarm. window: the number of samples of the trailing feature window. step: every step-th sample is used for training, since neighbouring samples are almost identical. fit(X, log); risk(X) returns the predicted probability over time; evaluate(X, log, threshold) reports the sample-wise and the event-wise measures discussed below.

```
targets = ["R.T.HI", "R.T.HH", "R.P.HI"]
fc = ak.AlarmForecaster(alarms=targets, horizon="10min", window=60, step=6)
fc.fit(X[X.index < cut], log.filter(end=cut))
print(fc.evaluate(X[X.index >= cut], log.filter(start=cut), threshold=0.5))

```

Example 08_prediction/plot_02_predictive_alarms:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_02_predictive_alarms.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_02_predictive_alarms.ipynb)

Trained on the first two weeks and tested on the following two, the risk of a high reactor temperature or pressure alarm within ten minutes reaches an area under the ROC curve of 0.71. At a risk threshold of one half, two thirds of the warnings are followed by an alarm, and two thirds of the alarms are preceded by at least one warning, with a median lead time of 220 seconds (fig. [9.3]). Most samples before an alarm, however, are not flagged, so the sample-wise recall is only 13 percent: the warning usually comes in the last minutes, when the reactor temperature has already begun to rise.

![Figure 9.3](https://complexsystemsintelligence.github.io/alarmkit/book/figures/08_prediction/plot_02_predictive_alarms_1.png)

Figure 9.3. Predicted risk of a reactor temperature or pressure alarm within ten minutes over four test days; vertical lines mark the actual alarms.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_02_predictive_alarms.ipynb)[Example `plot_02_predictive_alarms.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_02_predictive_alarms.html)

The two recalls answer different questions, and only one of them is the operator’s. The sample-wise measures ask at every instant whether the prediction was right; the event-wise measures ask whether an alarm was announced at all, and how long before. An operator needs one warning per alarm, early enough, and few warnings without an alarm, so the event-wise recall, the precision of the warnings and the lead time are the numbers to report. The lead time has a physical bound: an alarm caused by a sudden failure is not announced by the measurements, and no classifier will predict it.

A predictive alarm is a new alarm and must meet the requirements of every other alarm: it has to be rationalised, have a defined response, and be included in the performance metrics of chapter [3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#measuring-alarmsystem-performance). Its first use is often in the design phase, where a risk that rises well before the alarm shows that the limit could be placed at an earlier and more informative point.

### 9.5 A recurrent network that reads alarm sequences

The predictors of the previous sections treat every alarm as a symbol without properties. For a Markov model, the high and the high-high alarm of the same temperature are as different as two alarms from opposite ends of the plant, and what was learned about one says nothing about the other. Their memory is also fixed: whatever happened more than m events ago is forgotten, however important. A recurrent neural network removes both limitations. It learns a representation in which similar alarms are close to each other, and it carries a memory along the sequence whose content it learns to manage. Dörgő, Pigler and Abonyi trained such a network to read the alarm sequence of a fault and to name the fault [[24]]. The network has three layers (fig. [9.4]), and each of them has a meaning that can be inspected afterwards. The example 08_prediction/plot_03_lstm ([gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_03_lstm.html), [Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_03_lstm.ipynb)) trains the network step by step.

![Figure 9.4](https://complexsystemsintelligence.github.io/alarmkit/book/main_web8x.svg)

Figure 9.4. The recurrent classifier unrolled along a sequence of four alarms. Every alarm is mapped to its embedding vector; the same LSTM cell reads the vectors one after the other and passes its activity𝐡and cell state𝐜on; the softmax layer turns the last activity into the probabilities of the faults.

The first layer is the embedding. An alarm enters the network as a one-hot vector 𝐮t, a vector with as many elements as there are alarms and a single one at the place of the alarm. The embedding matrix 𝐄 has one row of ne numbers for every alarm, and 𝐱t=𝐄𝖳𝐮t simply selects the row of the alarm. The rows are parameters and are learned with the rest of the network. Because the following layers see an alarm only through its ne numbers, two alarms that should lead to the same conclusion are pushed towards similar rows during training, and the trained embedding is a map of the alarms by their diagnostic meaning. With a few dimensions, four in the original work, the map can be analysed, which section [10.3](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#what-the-recurrent-network-learned) does.

The second layer is the memory. A recurrent layer keeps a vector of activities 𝐡t and updates it at every element of the sequence from the element and from its own previous value; the same weights are used at every step, so a sequence of any length can be read. In the simplest recurrent layer the new activity is a squashed linear function of the two inputs. Such a layer forgets quickly, and it is hard to train, because the error signal that must travel back along the sequence is multiplied by the same matrix at every step and shrinks or explodes. The long short-term memory cell of Hochreiter and Schmidhuber solves this with a second vector, the cell state 𝐜t, that is changed only by element-wise gates [[62]]. With 𝐳t=[𝐡t−1,𝐱t], the logistic function σ and element-wise products ⊙,

𝐟t=σ(𝐖f𝐳t+𝐛f),𝐢t=σ(𝐖i𝐳t+𝐛i),𝐠t=tanh⁡(𝐖g𝐳t+𝐛g),𝐜t=𝐟t⊙𝐜t−1+𝐢t⊙𝐠t,𝐨t=σ(𝐖o𝐳t+𝐛o),𝐡t=𝐨t⊙tanh⁡(𝐜t).(9.3)

The equations read as a small procedure. The candidate 𝐠t is what the present alarm, seen in the light of the present activity, would add to the memory. The input gate 𝐢t, a vector of numbers between zero and one, decides how much of the candidate is written into each unit; an alarm that says nothing new about the fault can be let through with a gate near zero. The forget gate 𝐟t decides how much of the old content is kept; a gate near one carries a unit unchanged over many alarms, and a gate near zero erases what a later alarm has made obsolete. The output gate decides how much of the memory is shown to the next step and to the classifier. Each of the nU units is thus a small store with a learned policy of writing, keeping and reading. In alarm terms: a unit can come to mean “a reactor temperature alarm has been seen”, keep this through a series of unrelated compressor alarms, and release it when a pressure alarm arrives that only makes sense together with it.

The third layer is the classifier. The activity after the last alarm, 𝐡T, summarises the sequence, and the softmax layer turns it into probabilities,

| P(y=k∣s1,…,sT)=exp⁡(𝐯k𝖳𝐡T+ck)∑lexp⁡(𝐯l𝖳𝐡T+cl), | (9.4) |
|---|---|

one for every fault. The same network predicts the next alarm when the classes are the alarms themselves and the sequence is cut at its last alarms.

Training adjusts all parameters together so that the probability of the true class is high. The loss is the cross-entropy, the mean over the training sequences of −ln⁡P(y∣s1,…,sT) for the true class y; it is zero for a perfect and confident classifier, ln⁡K for K equally likely classes, and it punishes confident errors heavily. Its gradient is computed by running the chain rule backwards through the unrolled network of fig. [9.4], from the softmax through every cell to the embedding, which is called backpropagation through time. The parameters are then moved against the gradient in small steps, one for every batch of sequences, with the Adam rule, which scales the step of every parameter by the recent size of its gradients (algorithm [9.2]). A network of this kind has more than enough parameters to memorise a few hundred sequences, so the training must be stopped in time: a share of the training sequences is held out, the loss on it is computed after every pass, and the parameters of the pass with the lowest validation loss are kept.

![Algorithm\special {t4ht^+}](https://complexsystemsintelligence.github.io/alarmkit/book/main_web9x.svg)

LSTMSequenceClassifier implements this architecture and its training in numpy, so it needs no deep-learning framework, and its gradients are checked against finite differences in the test suite. It is a scikit-learn classifier whose inputs are lists of alarms.

LSTMSequenceClassifier(embedding_dim=4, n_units=16, max_len=10, truncate="head", epochs=60, batch_size=32, learning_rate=0.02, l2=1e-4, validation_fraction=0.0, patience=10, random_state=0)

embedding_dim: ne; two to eight for a few dozen to a few hundred alarms. n_units: nU, the size of the memory; about the number of classes is a sound start. max_len: the number of alarms read; truncate="head" keeps the first alarms, for early fault isolation, "tail" the last ones, for next-event prediction. epochs, patience, validation_fraction: the upper limit of training and the early stopping; set a validation share whenever the data allow. learning_rate: the step size of Adam. l2: a penalty on large weights. After fit: history_ (the losses per epoch), embedding_ and embedding_frame(), states_; predict_proba; transform returns the activities 𝐡T.

### 9.6 Training the network and reading its results

The size of the network should be set against the size of the data before anything is trained. With V alarms and K classes the network has Vne embedding parameters, 4nU(nU+ne+1) parameters in the LSTM cell and K(nU+1) in the softmax layer. For the experiment below, with 55 alarms, eleven faults, ne=4 and nU=16, that is 228, 1344 and 187 parameters, about 1750 in all, against 256 training sequences. The network can memorise them, and only the validation loss tells when it starts to.

```
train = fault_sequences(ak.datasets.load_plant(days=56, random_state=0, state_based=True))
test = fault_sequences(ak.datasets.load_plant(days=28, random_state=3, state_based=True))
lstm = ak.LSTMSequenceClassifier(embedding_dim=4, n_units=16, max_len=6, epochs=150, learning_rate=0.02,
                                 validation_fraction=0.2, patience=25, random_state=0)
lstm.fit(train, train.labels)
print(len(train), "training and", len(test), "test sequences")
print("LSTM accuracy:", round(lstm.score(test, test.labels), 3))
rf = ak.AlarmFaultClassifier(first_k=6).fit(train, train.labels)
print("bag of the first 6 alarms + random forest:", round(rf.score(test, test.labels), 3))

```

Example 08_prediction/plot_03_lstm:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_03_lstm.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_03_lstm.ipynb)

The training data are the alarms of the first fifteen minutes after the 320 faults of eight weeks of the benchmark plant, the test data those of 168 faults of four other weeks; the network reads the first six alarms. The curves of the two losses are the first thing to read (fig. [9.5], left). Both start near ln⁡11≈2.4, the loss of knowing nothing. The training loss falls quickly and keeps creeping down; the validation loss follows it for the first ten epochs, flattens, reaches its minimum at epoch 56 and then rises while the training loss still improves. From there on the network is learning the training sequences by heart. Training stops 25 epochs later, and the parameters of epoch 56 are kept. Other shapes have their own diagnoses. A validation loss that never comes near the training loss means too few data for the size of the network; two losses that stay high together mean a network that is too small or a learning rate that is too low; a loss that jumps up and down means a learning rate that is too high.

The network classifies 91 percent of the test faults correctly. The confusion matrix shows where the remaining errors are (fig. [9.5], right): nine of the eleven faults are recognised almost without error, and most of the errors are reboiler fouling taken for cooler fouling. These are the two slow faults that section [7.5](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#characterising-faults-by-their-alarm-patterns) found to have no reliable alarm pattern, so the error is a property of the alarm system and not of the classifier: the alarms do not tell the two apart.

![Figure 9.5](https://complexsystemsintelligence.github.io/alarmkit/book/figures/08_prediction/plot_03_lstm_1.png)

Figure 9.5. Training and validation loss of the LSTM classifier (left) and the confusion matrix of the test faults (right).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_03_lstm.ipynb)[Example `plot_03_lstm.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_03_lstm.html)

A random forest on the bag of the first six alarms reaches 92 percent. On data of this size a simple representation competes well with the recurrent network, and the comparison should always be made; the network earns its place by what it gives beyond the label.

The first of these is the course of its belief along the sequence. The network can be asked after every alarm, and its answers show which alarm carried the decision.

```
case = next(e for e in test if e.states[:4] == ["R.T.HI", "R.CWT.HI", "R.T.HH", "R.P.HI"])
names = ak.datasets.PlantSimulator.fault_table().set_index("fault_id")["fault"]
belief = np.vstack([lstm.predict_proba([case.states[:k]])[0] for k in range(1, 7)])
for k in range(1, 7):
    best = int(np.argmax(belief[k - 1]))
    print(f"{k}  {case.states[k - 1]:9s} -> F{lstm.classes_[best]} {names[lstm.classes_[best]]:35s} p = {belief[k - 1, best]:.2f}")
by_length = [np.mean(lstm.predict([e.states[:k] for e in test]) == np.array(test.labels)) for k in range(1, 7)]
print("accuracy after 1..6 alarms:", np.round(by_length, 2))

```

Example 08_prediction/plot_03_lstm:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_03_lstm.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_03_lstm.ipynb)

For a fault of the stuck coolant valve that raises the reactor high temperature, the high coolant temperature, the reactor high-high temperature and the reactor high pressure alarm, the network first names the high coolant supply temperature, with a probability of 0.79 after one alarm and 0.99 after two (fig. [9.6], left). The three temperature alarms are what both faults produce. The pressure alarm is what only the stuck valve produces, and with it the probability of this fault jumps to 0.92 and then to one. The figure is an explanation an operator can follow, and it names the alarm that matters for telling these two faults apart.

The same figure carries a warning about the probabilities. After two alarms the network was 99 percent sure of the wrong fault. It was trained on sequences of six alarms and has never been told that a short sequence is an unfinished one. Over all test sequences its accuracy is 32 percent after one alarm, 50 percent after three, 74 percent after four and 91 percent after six (fig. [9.6], right), well below the 67 percent that the classifier of section [10.2](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#isolating-faults-from-the-first-alarms), trained on the first alarm alone, reaches on the same kind of data. A network that is to be used early must be trained on short sequences as well, or separately for every length, as in the benchmark below. And a probability of a softmax layer is a statement about the training data: on the complete test sequences the answers given with more than 0.95 are right in 97 percent of the cases, but the less confident ones only in about seven of ten, and a sequence unlike anything in the training data can receive a confident answer too.

![Figure 9.6](https://complexsystemsintelligence.github.io/alarmkit/book/figures/08_prediction/plot_03_lstm_2.png)

Figure 9.6. Predicted probabilities of four faults after each alarm of a sequence of the stuck reactor coolant valve (left), and the test accuracy of the network as a function of the number of alarms it is shown (right).

The second gift of the network is its parameters. The embedding is a learned map of the alarms and the activities 𝐡T a learned map of the sequences; section [10.3](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#what-the-recurrent-network-learned) analyses both and derives from them which alarms carry diagnostic information and which do not.

### 9.7 The network on its original benchmark

The benchmark plant is our own; the network should also be tested on the data it was proposed with. The package bundles the 2200 sequences of the vinyl-acetate benchmark of the original paper (section [2.5](https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#public-benchmarks)), two hundred for each of eleven faults. The paper asked three questions about the representation of the sequences, and the example repeats them with seven-fold cross-validation. The first is which events to include: alarms only (encoding A), alarms and the warnings that precede them (B), or also the returns to the normal range (C). The second is whether the temporal predicates of section [7.2](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#relations-between-alarm-intervals) help; with them a sequence of k events is written as 2k−1 symbols, the events alternating with the relations between them. The third is how many events are needed.

```
def lstm(length):
    return ak.LSTMSequenceClassifier(embedding_dim=4, n_units=11, max_len=length, epochs=300, learning_rate=0.02,
                                     validation_fraction=0.1, patience=30, random_state=0)


scores = {}
for name in ("A", "B", "C"):                      # alarms / alarms + warnings / + normal range
    eps = ak.datasets.load_vam_sequences(name, relations=True, n_events=5)
    scores[name] = cross_val_score(lstm(9), eps.sequences, np.array(eps.labels), cv=cv)
print(pd.DataFrame(scores).agg(["mean", "std"]).round(3))

```

Example 08_prediction/plot_04_vam_benchmark:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_04_vam_benchmark.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_04_vam_benchmark.ipynb)

With five events and their temporal predicates, the encoding with alarms and warnings gives 92.7 percent accuracy, against 87.7 percent with alarms only and 86.2 percent when the normal range is also an event (fig. [9.7]). The order agrees with the paper, which reported about 91 percent for the same encoding: warnings add information, while the normal-range events dilute it.

```
rows = 
for k in (1, 2, 3, 4, 5, 6):
    for rel in (True, False):
        eps = ak.datasets.load_vam_sequences("B", relations=rel, n_events=k)
        acc = cross_val_score(lstm(2 * k - 1 if rel else k), eps.sequences, np.array(eps.labels), cv=cv)
        rows.append({"events": k, "predicates": rel, "accuracy": acc.mean(), "std": acc.std()})
    eps = ak.datasets.load_vam_sequences("B", n_events=k)
    rf = cross_val_score(ak.AlarmFaultClassifier(first_k=k), eps.sequences, np.array(eps.labels), cv=cv)
    rows.append({"events": k, "predicates": "forest", "accuracy": rf.mean(), "std": rf.std()})
res = pd.DataFrame(rows)
print(res.pivot(index="events", columns="predicates", values="accuracy").round(3))

```

Example 08_prediction/plot_04_vam_benchmark:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_04_vam_benchmark.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_04_vam_benchmark.ipynb)

One event identifies the fault in 87 percent of the cases, two in 91 and three in 92 percent, after which the accuracy does not improve, as the paper also found. The temporal predicates make no measurable difference, and a random forest on the bag of the same events equals the network at every length. The embedding of the trained network ranks the high alarm of the circulation stream temperature among the most significant alarms, one of the characteristic alarms that the paper also lists.

![Figure 9.7](https://complexsystemsintelligence.github.io/alarmkit/book/figures/08_prediction/plot_04_vam_benchmark_1.png)

Figure 9.7. Seven-fold cross-validated accuracy of fault isolation on the vinyl-acetate benchmark: the three encodings with five events (left) and the effect of the number of events for the network with and without temporal predicates and for a random forest (right).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/08_prediction/plot_04_vam_benchmark.ipynb)[Example `plot_04_vam_benchmark.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_04_vam_benchmark.html)

The two negative findings are as useful as the positive one. In this benchmark the fault is decided by which events occur first, so neither the order within the first events nor the relations of their intervals add anything, and a model without memory does as well as one with it. The recurrent network is the right tool where the same events in a different order mean different things; whether a given plant is of that kind is an empirical question, and the comparison with a bag-of-events model answers it.

### 9.8 Choosing a predictor

The predictors of this chapter are ordered by how much they assume and how much data they need (table [9.1]). The counting models need little data, cannot overfit badly, and their answers can be traced to the past cases they were counted from; they should be the first model on any log and the baseline of every other. The progression predictor gives precedents and several steps at once. The event tree is a way of presenting any of them honestly. The forecaster is the only one that can warn before the first alarm, and the only one that needs process data. The recurrent network needs the most data and the most care, hundreds of sequences per class for a network of the size used here, and it repays them where order matters and where its embedding and activities are wanted for analysis.

Recurrent networks are no longer the only neural sequence models; transformers have been proposed for alarm prediction as well [[63]]. They need far more data than the logs used here and are outside the scope of a package without a deep-learning framework, but every such model that exposes predict_proba can be scored, rolled forward and turned into an event tree with the functions of this chapter.

Whatever the model, a prediction shown to an operator is an intervention in a safety-related task. It should come as a short list or a tree and not as a single verdict, with the cases it rests on where the model allows, and its accuracy on recent data should be monitored like any other indicator of the alarm system (chapter [11](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#bringing-alarm-analytics-into-operation)).

Table 9.1. The predictors of this chapter: what they need, what they return, and when to choose them.

| Method | Needs | Returns | Choose when |
|---|---|---|---|
| NextAlarmPredictor | past sequences | distribution of the next event | always first; baseline; short lists for the operator |
| ProgressionPredictor | past sequences | continuation over several steps, with precedents | recurring long scenarios; explanations by past cases |
| predict_sequence, event_tree | any next-event model | most probable scenario; tree of scenarios with probabilities | showing what may follow and how uncertain it is |
| AlarmForecaster | process data and alarm log | risk of an alarm within a horizon; lead time | slow drifts towards a limit; redesign of limits |
| LSTMSequenceClassifier | many labelled sequences | class probabilities; embedding; activities | order matters; analysis of what the alarms mean |
