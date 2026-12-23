# 2 Alarm data: logs, configuration, hierarchy and benchmarks

> Every method of the book works on three kinds of data: the alarm and event log, the master alarm database and the plant hierarchy, with the process data behind them where available.

Source: https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html

## Chapter 2
Alarm data: logs, configuration, hierarchy and benchmarks

Every method of the book works on three kinds of data: the alarm and event log, the master alarm database and the plant hierarchy, with the process data behind them where available. This chapter describes their structure and the data structures of the package that hold them, then introduces the data sets used throughout the book: the simulated benchmark plant, whose faults are known, the real log of an alkylation plant, and the public benchmarks of the literature.

| Lifecycle stage | All stages; the master alarm database is the product of rationalisation (C) and the reference of management of change (I) |
|---|---|
| The standards ask | An alarm and event record of every state change; a master alarm database with the rationalised attributes of every alarm; periodic comparison of the running configuration with it |
| Question | What do the control system and the alarm documentation record, and how must the records be shaped before any analysis? |
| Input | Alarm and event journal, process historian, master alarm database, plant hierarchy |
| Result | AlarmLog, MasterAlarmDatabase, PlantHierarchy and EpisodeSet objects; two benchmark data sets |

### 2.1 The alarm and event log

A control system records every alarm transition in its alarm and event (A&E) journal: the alarm becomes active, the operator acknowledges it, it returns to normal, it is shelved or suppressed and later released. The journal also records operator actions taken through the console and system events. Table 2.1 of Dörgő’s thesis lists the attributes found in industrial journals [[1]]: the tag, the alarm type or condition (LL, LO, HI, HH and their variants), the actual limit, the activation and return-to-normal time stamps, the description, the event type, the priority, the shelving and suppression flags and, for parameter changes, the old and new values.

Behind these records is the state model of an alarm that the standards define [[5]]. An alarm is normal until the process condition becomes true. It then becomes active and unacknowledged, and it is annunciated: it sounds and flashes. The acknowledgement of the operator silences it, and the return of the process to normal, beyond the deadband, clears it; when the process returns before the acknowledgement, the alarm passes through the state of an unacknowledged return to normal instead (fig. [2.1]). Three further states take an alarm away from the operator without clearing its cause. A shelved alarm is hidden by the operator for a limited time; an alarm suppressed by design is hidden by logic, for example while its unit is shut down; and an alarm out of service is disabled for maintenance. Each transition is a row of the journal, and each of the three hiding states must be authorised and visible, which is why the performance indicators of chapter [3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#measuring-alarmsystem-performance) count them.

![Figure 2.1](https://complexsystemsintelligence.github.io/alarmkit/book/main_web1x.svg)

Figure 2.1. The states of an alarm and the transitions that the journal records. The three hiding states (dashed) can be entered from any state and remove the alarm from the operator’s list without clearing its cause.

The package represents a log as a sequence of annunciations. An annunciation is an event e=⟨s,ts,te⟩: an alarm state s=⟨v,a⟩ — a tag v with a condition a, written as TI-101.HI — that is active from ts to te. The log L={e1,…,eN} is ordered by activation time. Operator actions and system events are annunciations without an end. The AlarmLog class holds the log as a pandas table with the canonical columns alarm, tag, condition, start, end, priority and kind ("alarm", "warning", "action" or "event"); any other column — acknowledgement time, console, unit, trace, ground-truth fault — is kept.

```
t0 = pd.Timestamp("2025-05-01 08:00")
events = pd.DataFrame({
    "tag":       ["TI-101", "PI-205", "TI-101", "LI-310", "PI-205", "FV-101"],
    "condition": ["HI",     "LO",     "HI",     "HH",     "LO",     ""],
    "start": t0 + pd.to_timedelta([5, 40, 190, 195, 240, 270], unit="s"),
    "end":   t0 + pd.to_timedelta([90, 120, 200, 540, 360, None], unit="s"),
    "priority": [3, 2, 3, 1, 2, None],
    "kind": ["alarm", "alarm", "alarm", "alarm", "alarm", "action"],
})
log = ak.AlarmLog(events)
print(log)
print(log.durations().tolist())

```

Example 01_data/plot_01_alarm_log:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_01_alarm_log.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/01_data/plot_01_alarm_log.ipynb)

Many control systems export one row per transition rather than one row per annunciation. AlarmLog.from_transitions pairs the activation of an alarm with its next return to normal, attaches the acknowledgement time, and turns action rows into action events.

```
dcs = pd.DataFrame({
    "time": t0 + pd.to_timedelta([5, 20, 90, 190, 200], unit="s"),
    "alarm": ["TI-101.HI"] * 5,
    "event": ["ALM", "ACK", "RTN", "ALM", "RTN"],
})
print(ak.AlarmLog.from_transitions(dcs).to_frame()[["alarm", "start", "end", "ack"]])

```

Example 01_data/plot_01_alarm_log:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_01_alarm_log.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/01_data/plot_01_alarm_log.ipynb)

Three derived representations recur in the book. The binary matrix 𝐁∈{0,1}T×|𝒮| marks, on a regular time grid, the bins in which each state is active (or activated); it feeds correlation and causality analysis. Counts per bin give alarm rates. Traces — chains of events separated by quiet periods longer than a gap — cut the log into episodes that sequence methods can work on; alarm floods are another kind of episode (chapter [8](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#detecting-comparing-and-classifying-alarm-floods)). The timeline of fig. [2.2] shows the log of the listings, which is small enough to follow every step by eye. An EpisodeSet holds episodes as sequences of states with their times and optional labels.

```
B = log.alarms_only().to_binary("1min", mode="active")   # time x state, 1 while active
print(B.sum())
traces = log.segment(gap="60s")                           # chains separated by quiet periods
print(traces, traces.sequences)

```

Example 01_data/plot_01_alarm_log:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_01_alarm_log.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/01_data/plot_01_alarm_log.ipynb)

![Figure 2.2](https://complexsystemsintelligence.github.io/alarmkit/book/figures/01_data/plot_01_alarm_log_1.png)

Figure 2.2. The small alarm log of the listings as a timeline: one row per state, bars from activation to return to normal, coloured by priority; the diamond is an operator action.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/01_data/plot_01_alarm_log.ipynb)[Example `plot_01_alarm_log.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_01_alarm_log.html)

### 2.2 Configuration and hierarchy

The master alarm database (MAD) is the rationalised definition of every alarm: tag, condition, limit, deadband, on- and off-delay, priority, the consequence of ignoring the alarm, the corrective action and the allowable response time. The MasterAlarmDatabase class holds it as a table. Its apply method runs the configuration on process data — limit checking with deadband hysteresis and delay-timers, exactly as a control system would — and returns the alarm log that the configuration would have raised. Its audit method compares it with the configuration found in the control system and lists every deviating attribute; the daily number of deviations is the enforcement metric of section [3.4](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#the-operators-perspective).

Priorities follow from the severity of the consequence and the time available to respond. The function priority_from_matrix implements the usual ISA-18.2 style matrix: a severe consequence with less than ten minutes to respond is priority 1, a minor consequence is priority 3 whatever the time.

Alarms of a large plant only make sense in their place. The ISA-95 standard organises a site into areas, production units, units and the sensors and actuators of the units [[22]]. A PlantHierarchy maps every tag to its ancestors, rolls a log up to any level (replacing each alarm by its production unit, for example) and annotates a log with the level columns. Chapters [6](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#finding-related-alarms-and-the-paths-of-propagation) and [7](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#mining-temporal-patterns-and-suppressing-predictable-alarms) use it to analyse how malfunctions spread from unit to unit.

### 2.3 The benchmark plant

Research on alarm management suffers from the lack of reproducible data: industrial logs are confidential, and they never say which alarms were caused by which fault. Dörgő extended the vinyl-acetate simulator of Chen et al. [[23]] for this purpose in MATLAB; the package follows the same idea in Python, with a model reduced to deviation-variable dynamics so that weeks of operation run in seconds.

The simulated plant has three areas (table [2.1]). In the reaction area a feed tank, a mixer that joins the fresh feed with the gas recycle, a preheater and an exothermic reactor with a coolant loop; in the separation area a cooler, a flash separator and a recycle compressor; in the purification area a distillation column with reboiler, condenser and a decanter. Twenty-six variables are measured every five seconds and eleven PI loops keep levels, temperatures, flows and pressures at their setpoints. The plant switches between low, normal and high throughput, the operators change setpoints from time to time, and the recycle compressor occasionally surges.

Table 2.1. Faults of the benchmark plant.

| Id | Fault | Type | Operator action |
|---|---|---|---|
| 1 | feed valve stuck closed | stuck valve | OP.FEED_BYPASS |
| 2 | preheater duty stuck high | stuck actuator | OP.PH_MANUAL |
| 3 | reactor coolant valve stuck closed | stuck valve | OP.COOLANT_BYPASS |
| 4 | separator liquid valve stuck closed | stuck valve | OP.SP_DRAIN |
| 5 | compressor trip | stuck actuator | OP.K_RESTART |
| 6 | reboiler fouling | slow drift | OP.REBOILER_SWITCH |
| 7 | reflux pump trip | stuck actuator | OP.REFLUX_SPARE_PUMP |
| 8 | reactor temperature sensor bias | sensor fault | OP.RT_SENSOR_CHECK |
| 9 | cooler fouling | slow drift | OP.COOLER_CLEAN |
| 10 | decanter valve stuck open | stuck valve | OP.DC_MANUAL |
| 11 | coolant supply temperature high | utility disturbance | OP.UTILITY_CALL |

Faults arrive at random, on average every three hours, and last from a few minutes to an hour. The alarm limits come from a fault-free reference day, as in the thesis: each variable has a HI and a LO limit outside the range seen in normal operation, and the six critical variables also have HH and LL limits, with deadbands and two-sample delay-timers. Three artefacts of a non-rationalised system are configured on purpose: the motor-current alarm of the compressor has no deadband and chatters whenever the compressor surges, the decanter temperature alarm sits below the high-throughput operating point and stands for days, and the separator temperature alarm duplicates the cooler outlet alarm. With nuisance=False the same plant runs with these three alarms rationalised, and with state_based=True the throughput-sensitive flow alarms use mode-dependent limits.

The simulated operator acknowledges most alarms within a minute or two, shelves the chattering alarm for half an hour when it activates three times within five minutes, and recognises three faults out of four, taking the corrective action of table [2.1], which ends the fault. Every annunciation carries the fault that was active when it was raised (fault_id, 0 for normal operation), the console of the operator, the area and the production unit.

```
res = ak.datasets.load_plant(days=28)            # cached PlantSimulator(days=28, random_state=0).run()
print(res.log)
print(res.X.shape, "samples x variables;", len(res.faults), "faults;", len(res.surges), "compressor surges")
print(res.faults["fault"].value_counts().head(4))
print(res.mad)
print(res.hierarchy)

```

Example 01_data/plot_02_plant_simulator:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_02_plant_simulator.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/01_data/plot_02_plant_simulator.ipynb)

Four weeks contain 175 faults and some 33,000 alarm annunciations. Figure [2.3] follows one fault — the reactor coolant valve stuck closed — through the reactor temperature and the alarm log: the temperature crosses its HI and HH limits, the alarms spread to the reactor pressure, the cooler, the separator and the compressor, and three minutes after the onset the operator opens the coolant bypass, which ends the fault.

```
f = res.faults[res.faults["fault_id"] == 3].iloc[0]          # reactor coolant valve stuck closed
win = res.X.loc[f["start"] - ak.to_timedelta("20min"): f["end"] + ak.to_timedelta("40min")]
lim = res.mad.limits()["R.T"]
fig, axes = plt.subplots(2, 1, figsize=(9, 5.5), height_ratios=[1, 1.4])
plot_limits(win["R.T"], {"HI": lim["HI"], "HH": lim["HH"]}, labels=res.labels, ax=axes[0],
            title="Reactor temperature, fault 3 shaded")
plot_timeline(res.log, start=win.index[0], end=win.index[-1], ax=axes[1], color_by="punit")

```

Example 01_data/plot_02_plant_simulator:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_02_plant_simulator.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/01_data/plot_02_plant_simulator.ipynb)

![Figure 2.3](https://complexsystemsintelligence.github.io/alarmkit/book/figures/01_data/plot_02_plant_simulator_1.png)

Figure 2.3. A stuck coolant valve (fault 3, shaded) in the benchmark plant: the reactor temperature with its HI and HH limits (top), and the alarms raised in the same hour, coloured by production unit (bottom).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/01_data/plot_02_plant_simulator.ipynb)[Example `plot_02_plant_simulator.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_02_plant_simulator.html)

The numbers already contain a diagnosis. Six faults a day cannot explain twelve hundred annunciations a day; most of the load of this plant has other causes. The sunburst of fig. [2.4] shows them by distributing the annunciations over the hierarchy. Three tags dominate: the feed flow, whose alarms follow every change of throughput; the column bottom temperature, whose alarms react to the setpoint changes of the operators; and the motor current of the compressor, whose alarm chatters during surges. None of the three is related to a fault, and chapters [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing) and [5](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#designing-informative-alarms) remove them one by one.

![Figure 2.4](https://complexsystemsintelligence.github.io/alarmkit/book/figures/01_data/plot_02_plant_simulator_2.png)

Figure 2.4. The alarm load of four weeks over the plant hierarchy: areas (inner ring), production units and tags (outer ring).

### 2.4 The alkylation-plant log

The second data set is real. The anonymised alarm and operator-action log of the hydrofluoric-acid alkylation plant of an oil refinery was published with the network-based visualisation of frequent sequences of Bántay and Abonyi [[19]]; the same plant is the case study of the before–after comparison in Dörgő’s thesis. It contains 28,536 events from September to December 2020: 6,252 alarm activations of codes 100–499, written A300, and 22,284 operator actions of codes above 1000, written O1084, grouped into 3,956 traces. It has activation times only, so it shows what the methods can do with the most common kind of industrial log.

The two data sets complement each other, and the book uses each where it can teach something. The benchmark plant has everything: process data, return-to-normal times, the true faults and a documented configuration, so methods can be checked against the truth. The alkylation log has none of these, but it has what no simulator provides, the behaviour of real operators over four months. It carries the chapters on compression, log partition, next-event prediction and operator actions, and it is the reminder that a method which needs return times, labels or process data cannot be applied to most logs as they come.

```
alk = ak.datasets.load_alkylation()
print(alk)
print(alk.summary().head(5)[["kind", "count"]])

```

Example 01_data/plot_01_alarm_log:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_01_alarm_log.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/01_data/plot_01_alarm_log.ipynb)

### 2.5 Public benchmarks

A third bundled data set is the benchmark of the recurrent network of chapter [9](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#predicting-alarms): the 2200 alarm sequences that follow eleven controller faults of the simulated vinyl-acetate process, published with the paper of Dörgő, Pigler and Abonyi [[24]]. load_vam_sequences returns them as a labelled EpisodeSet in the three encodings of the paper (alarms only, alarms and warnings, and with the normal range as an event), with or without the temporal predicates between the events.

Two public alarm datasets complement the bundled data; they cannot be redistributed and must be downloaded by the user. The Tennessee-Eastman-Process alarm management dataset of Manca [[20], [25]] contains process and alarm data of repeated, labelled abnormal situations; load_tep_alarms reads its alarm transitions into an AlarmLog with the scenario as label. The vinyl-acetate-monomer alarm flood dataset of Chen and Hu [[21]] contains alarm floods with their root causes; load_vam_floods reads it into an EpisodeSet. The Secure Water Treatment testbed [[26]], used in the thesis to show how multi-temporal sequences describe the operation of a tank, is read by load_swat, which turns sensor quantiles and actuator switches into events.
