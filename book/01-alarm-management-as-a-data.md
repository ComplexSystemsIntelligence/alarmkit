# 1 Alarm management as a data problem

> This chapter explains why alarm systems overload their operators, what the standards of alarm management require in each stage of the lifecycle, how the task of the operator orders the methods, and which data-analysis tasks…

Source: https://complexsystemsintelligence.github.io/alarmkit/book/01-alarm-management-as-a-data.html

## Chapter 1
Alarm management as a data problem

This chapter explains why alarm systems overload their operators, what the standards of alarm management require in each stage of the lifecycle, how the task of the operator orders the methods, and which data-analysis tasks follow. It then introduces the alarmkit package and ends with a first session and the roadmap of the book.

### 1.1 Why alarm systems fail

The purpose of an alarm, in the words of the EEMUA 191 guide, is to direct the operator’s attention towards plant conditions that require timely assessment or action [[2]]. When alarms were lamps and horns wired into a panel, each of them cost money and was added only after some thought. In a distributed control system an alarm is a few fields in a configuration table; defining one costs nothing, and removing one requires a justification that nobody has the time to write. The number of configured alarms has therefore grown with every project, and with the smart field devices of the last two decades a new wave of diagnostic messages joined them.

The consequences are well documented [[3], [4]]. The ISA-18.2 standard regards about six annunciated alarms per hour and operator position as very likely to be acceptable and twelve as the maximum manageable [[5]]; surveys of the oil and gas, petrochemical and power industries report average rates that are several times higher, with peaks of hundreds of alarms in ten minutes [[6], [7]]. A large share of these alarms are nuisance alarms: chattering alarms that activate and clear many times a minute, fleeting alarms that clear before anyone can react, standing alarms that stay active for days, and redundant alarms that repeat what another alarm has already said. Operators learn to ignore them — the cry-wolf effect described by Breznitz [[8]] — and with them, sometimes, the alarm that was real.

The most dangerous moment is the alarm flood. A malfunction propagates through the coupled units of a plant, every deviation crosses some limit, and the operator receives dozens of alarms within minutes, most of which are consequences of the same root cause. The information that would identify the cause is present in the flood, but it is buried in it.

### 1.2 What the standards require

Alarm management is one of the few fields of process automation in which the industry has agreed on what good looks like. The agreement is written in a small family of documents, and the methods of this book are tools for meeting their requirements; a method that answers no requirement of the lifecycle is a curiosity.

The first of them, the EEMUA 191 guide, appeared in 1999 as the answer of the British process industry to the Milford Haven explosion and is now in its third edition [[2]]. It gave the field its definition of an alarm and its benchmarks: the average and peak alarm rates an operator can handle, and the five performance levels from overloaded to predictive. ISA-18.2 turned the guidance into a standard built around a lifecycle [[5]], and IEC 62682 made it international [[9]]. NAMUR NA 102 gives the view of the German-speaking process industry [[10]], and API RP 1167 applies the lifecycle to pipeline control rooms [[11]]. Three neighbouring standards set the context. IEC 61511 places the alarm among the layers of protection, between the basic control system and the safety instrumented system: an alarm with a defined operator response may be credited as a protection layer, but only if the operator can be relied on to respond, which an overloaded alarm system makes impossible [[12]]. ISA-101 governs the displays on which alarms appear [[13]], and IEC 62264, known as ISA-95, the hierarchy of sites, areas, units and equipment to which every alarm belongs [[14]].

All of these documents start from the same definition. An alarm is an audible or visible means of indicating to the operator an equipment malfunction, a process deviation or an abnormal condition that requires a timely response [[5]]. Each part of the sentence is a test that data can apply. An annunciation that is never followed by any action did not require a response. An alarm that clears within seconds left no time for one. An alarm that always follows another indicated nothing new. EEMUA 191 spells the tests out as the properties of a good alarm: relevant, unique, timely, prioritised, understandable, diagnostic, advisory and focusing [[2]].

Table 1.1. The stages of the alarm management lifecycle of ISA-18.2 and IEC 62682, and what the data contribute to each.

| Stage | Purpose | Contribution of the data |
|---|---|---|
| A Philosophy | rules, roles, priorities and performance targets | targets against which the log is measured (chapter [3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#measuring-alarmsystem-performance)) |
| B Identification | find the conditions that need an alarm | informative limits from process data (chapter [5](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#designing-informative-alarms)) |
| C Rationalisation | justify, prioritise and document every alarm | evidence for the review: load, chatter, redundancy, response (chapter [10](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#supporting-the-operator)) |
| D Detailed design | limits, deadbands, delays, suppression logic, displays | delay-timers, suppression rules, display design (chapters [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing),[5](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#designing-informative-alarms),[7](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#mining-temporal-patterns-and-suppressing-predictable-alarms)and [10](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#supporting-the-operator)) |
| E Implementation | install, test, train | validated and documented models (chapter [11](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#bringing-alarm-analytics-into-operation)) |
| F Operation | the alarm system in use: response, shelving | flood recognition, prediction, diagnosis, recommended actions (chapters 8 to 10) |
| G Maintenance | repair and replacement, alarms out of service | stale and standing alarms (chapter [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing)) |
| H Monitoring and assessment | compare performance with the targets, find the problem alarms | performance metrics, bad actors, drift monitoring (chapters [3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#measuring-alarmsystem-performance)and [11](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#bringing-alarm-analytics-into-operation)) |
| I Management of change | authorised, documented changes | audit of the configuration, before–after comparison (chapters [2](https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#alarm-data-logs-configuration-hierarchy-and-benchmarks)and [3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#measuring-alarmsystem-performance)) |
| J Audit | periodic review of the whole process | all of the above, repeated |

The lifecycle has ten stages (table [1.1]). The philosophy document sets the rules. Every alarm is identified and then rationalised: is it needed, what happens if it is ignored, what should the operator do, how fast, and how important is it. The answers are recorded in the master alarm database. The alarms are designed in detail, implemented and operated; the system is maintained, monitored and assessed; and nothing changes without management of change. The loop never closes for good, because the performance of an alarm system decays as the plant, its equipment and its people change [[15]]. The standards say what each stage must achieve and leave the methods open. Monitoring must find the alarms that chatter, but the standard does not say how to measure chatter; rationalisation must remove redundant alarms, but nothing says how to find them among ten thousand tags. The chapters of this book fill these places.

### 1.3 The operator in the loop

The standards regulate the alarm system; the reason for the regulation is the person in front of it. The response of an operator to an abnormal situation has three steps: the deviation must be detected, its cause diagnosed, and the corrective action taken, all within the time the process allows before the consequence occurs [[5]]. Endsley’s theory of situation awareness describes the same steps from the side of cognition as three levels: the perception of the elements of the situation, the comprehension of what they mean together, and the projection of how the situation will develop [[16]].

The three levels order the methods of this book better than any technical classification. Perception fails when the alarms are too many, and the remedies are the measurement of load, the removal of nuisance alarms and the design of alarms that are raised only when they mean something (chapters 3 to 5). Comprehension fails when the operator cannot see which of thirty alarms is the cause and which are consequences, and the remedies are the analysis of correlation and propagation, the temporal patterns that explain a fault, and the recognition of a flood as an instance of a known scenario (chapters 6 to 8). Projection is the question of what comes next and what to do about it, which is answered by prediction, fault isolation and the recorded experience of other operators (chapters [9](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#predicting-alarms) and [10](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#supporting-the-operator)). The vision of the Operator 4.0, the operator whose abilities are extended by such tools, was one of the motivations of the research collected here [[17]].

### 1.4 The tasks and the data

Every stage of the lifecycle needs evidence, and most of the evidence is recorded. The alarm and event log of the control system lists every annunciation with its activation, acknowledgement and return-to-normal times, every shelving and suppression, and every operator action that went through the human–machine interface. The process historian stores the measurements behind the alarms. The master alarm database records the intended configuration. Figure [1.1] arranges the analysis tasks in the order in which they build on each other, and table [1.2] states for each task the question it answers.

![Figure 1.1](https://complexsystemsintelligence.github.io/alarmkit/book/main_web0x.svg)

Figure 1.1. The data-driven tasks of alarm management and the chapters that treat them. The results return to the plant through rationalisation and management of change; the plant produces new data, and the loop starts again.

Table 1.2. The tasks of data-driven alarm management: the question each of them answers, the level of situation awareness it serves, and the families of methods treated in the book.

| Task | Question | Serves | Methods |
|---|---|---|---|
| Measure (chapter [3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#measuring-alarmsystem-performance)) | How far is the system from the targets, and which alarms are responsible? | perception | load metrics, EEMUA levels, bad actors, seven categories of indicators |
| Clean (chapter [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing)) | Which annunciations carry no information? | perception | chatter index, run-length and duration filters, delay-timers |
| Design (chapter [5](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#designing-informative-alarms)) | Where should a limit be so that the alarm identifies a fault? | perception | FAR, MAR and delay analysis, decision trees, multivariate and state-based alarms |
| Relate (chapter [6](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#finding-related-alarms-and-the-paths-of-propagation)) | Which alarms belong together, and in which direction does a disturbance travel? | comprehension | similarity measures, clustering, propagation networks, transfer entropy |
| Explain (chapter [7](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#mining-temporal-patterns-and-suppressing-predictable-alarms)) | How does a malfunction unfold in time, and which alarms are predictable? | comprehension | multi-temporal sequence mining, suppression rules, grammar compression |
| Recognise (chapter [8](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#detecting-comparing-and-classifying-alarm-floods)) | Has this flood happened before? | comprehension | flood detection, sequence alignment, clustering, early classification |
| Predict (chapter [9](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#predicting-alarms)) | What comes next? | projection | Markov models, alignment-based progression, event trees, predictive alarms, recurrent networks |
| Support (chapter [10](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#supporting-the-operator)) | What is the cause, what did others do, and where should it be shown? | projection | fault isolation, embedding analysis, action recommendation, display design, rationalisation worksheet |
| Operate (chapter [11](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#bringing-alarm-analytics-into-operation)) | Can the model be trusted tomorrow? | all | validation in time, model cards, drift monitoring, online assistant |

The tasks build on each other. Measurement tells where the problems are and whether a change helped. Nuisance alarms must be removed before anything else, because they dominate every statistic computed on a raw log. Well-designed alarms carry information about faults; correlated alarms and the propagation paths of malfunctions show which alarms say the same thing; temporal patterns turn into suppression rules; past floods become a library that recognises a new flood; predictive models warn before the alarm; and classifiers and recommenders support the diagnosis. Finally, models that run in a plant must be validated, documented, monitored and kept honest.

### 1.5 How the chapters are built

Each chapter opens with a card that places its task in the lifecycle: the stage, what the standards ask there, the question the chapter answers, the data it needs and the result it delivers. The methods then follow one pattern. The idea of a method is stated in a sentence and shown on an example small enough to be computed by hand; the mechanism follows, with only as much notation as the example needs; then the parameters and how to choose them; then what the method returns and how its output is read; and finally when the method is the right choice and when it is not. A table at the end of the chapter compares the methods on these points.

The numbers and figures of a chapter come from example scripts of the package. Under every listing, a line names the script and links to its page in the example gallery and to a notebook that runs it. The gallery page tells the same story from the side of the practitioner, step by step, with the interpretation of every result, and links back to the section of the book that explains the method. A reader can therefore start from either side: from the theory and run the example, or from an example that resembles the problem at hand and follow the link to the theory.

### 1.6 The package

The alarmkit package implements these tasks in Python. It is the alarm-management member of a series of open toolboxes of the group, and it follows three principles.

The first is a small set of data structures. An AlarmLog holds the annunciations of a plant, a MasterAlarmDatabase the rationalised configuration, a PlantHierarchy the ISA-95 structure of areas, production units and tags, and an EpisodeSet the traces or floods that sequence methods work on (chapter [2](https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#alarm-data-logs-configuration-hierarchy-and-benchmarks)). Every analysis takes these objects and returns pandas tables or matplotlib figures.

The second is the estimator contract of scikit-learn [[18]]. Filters of alarm logs, vectorizers of episodes, alarm-limit designers, pattern miners, predictors and classifiers are configured in their constructor, learn in fit, and can be cloned, cross-validated and chained in pipelines. A chattering filter followed by a duration filter and a trace segmenter is a pipeline; a bag-of-alarms vectorizer followed by a random forest is a fault classifier; a grid search can tune both.

The third is reproducibility. The package contains a simulator of a reaction–separation–purification plant with a gas recycle and three areas, eleven fault types, operating modes, setpoint changes, compressor surges and an operator who acknowledges, shelves and acts (section [2.3](https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#the-benchmark-plant)). Every simulated annunciation carries the fault that was active when it was raised, so every supervised method can be scored. The package also contains the anonymised log of an industrial alkylation plant with 28,536 alarms and operator actions [[19]], and readers of the public Tennessee-Eastman and vinyl-acetate alarm datasets [[20], [21]].

Table 1.3. Modules of the package.

| Module | Contents |
|---|---|
| log, config | alarm logs, episodes, master alarm database, plant hierarchy |
| datasets | plant simulator, alkylation log, readers of public benchmarks |
| kpi | load, diagnostic, deployment, scaling, audit, design and operator metrics |
| preprocessing | chatter, duration and delay-timer filters, segmenters, vectorizers, window features |
| design | FAR, MAR and detection delay, Markov analysis, decision-tree limits, PCA and mode-based alarms |
| correlation, causality | similarity of alarms, clustering, transfer entropy, propagation networks |
| patterns | multi-temporal and hierarchical mining, suppression rules, compression |
| floods | detection, alignment, clustering, early and open-set classification |
| prediction | Markov and progression predictors, predictive alarms, LSTM classifier |
| diagnosis, operator | fault isolation, embedding analysis, process maps, action recommendation |
| hmi | workflows, display coefficient and data-driven design of operator displays |
| rationalization, mlops, llm | worksheets, validation, model cards, drift monitoring, online assistant, language support |
| viz | all figures of the book |

### 1.7 A first session

The package is installed with pip install alarmkit; it needs only numpy, scipy, pandas, scikit-learn, networkx and matplotlib. The following session simulates four weeks of the benchmark plant, measures its alarm load against the ISA-18.2 targets, removes the chattering annunciations and learns suppression rules from the first half of the history.

```
import alarmkit as ak

res = ak.datasets.load_plant(days=28)          # process data, alarms, faults
log = res.log
print(ak.isa_benchmark(log, by="console"))       # load against ISA-18.2

clean = ak.ChatterFilter().fit_transform(log)    # run-length based cleaning
train, test = ak.mlops.time_split(clean, 0.5)
rules = ak.SuppressionRules(min_confidence=0.8).fit(train.alarms_only())
print(rules.report(test))                        # what the rules would suppress
```

Every chapter that follows extends one line of this session into a method, its theory and its limits.

### 1.8 Roadmap of the book

Chapter [2](https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#alarm-data-logs-configuration-hierarchy-and-benchmarks) introduces the data: the structure of alarm and event logs, the master alarm database, the plant hierarchy, the benchmark plant and the real log. Chapter [3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#measuring-alarmsystem-performance) measures alarm systems with the seven categories of metrics of Dörgő et al. and shows, on a before–after comparison, why the alarm rate alone is a poor judge of quality. Chapter [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing) treats chattering, fleeting and standing alarms with chatter indices, run-length filters and delay-timers. Chapter [5](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#designing-informative-alarms) designs informative alarms: the trade-off between false alarms, missed alarms and detection delay, limits chosen by decision trees, multivariate and state-based alarms. Chapter [6](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#finding-related-alarms-and-the-paths-of-propagation) finds correlated alarms and the paths along which malfunctions spread. Chapter [7](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#mining-temporal-patterns-and-suppressing-predictable-alarms) mines multi-temporal and hierarchical patterns and turns them into suppression rules. Chapter [8](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#detecting-comparing-and-classifying-alarm-floods) detects, compares, clusters and classifies alarm floods.

The last three chapters turn to the operator and to the plant in operation. Chapter [9](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#predicting-alarms) predicts the next alarm, the progression of an alarm sequence and alarms from process data. Chapter [10](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#supporting-the-operator) diagnoses faults from alarms, analyses what a recurrent network learned about them, and supports the operator with the experience recorded in the log and with displays designed around the scenarios. Chapter [11](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#bringing-alarm-analytics-into-operation) brings the models into operation: validation, model cards, drift monitoring, an online assistant, language models and a benchmark suite. The appendices list the API and the example scripts.
