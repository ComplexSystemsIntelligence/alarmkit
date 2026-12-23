> Event-by-event operator support. For every incoming event the assistant updates the set of active alarms and the recent history and returns its annotations: whether a suppression rule predicted the alarm, whether a flood is in…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.OnlineAssistant.html

# alarmkit.mlops.OnlineAssistant

classalarmkit.mlops.OnlineAssistant(*rules=None*, *predictor=None*, *flood_classifier=None*, *recommender=None*, *flood_threshold=10*, *window='10min'*, *history=30*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/mlops.html#OnlineAssistant)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Event-by-event operator support.

For every incoming event the assistant updates the set of active alarms and the recent history and returns its annotations: whether a suppression rule predicted the alarm, whether a flood is in progress and which historical flood it resembles, the expected next alarms, and the actions that operators took in similar situations.

Parameters:

**rules**`SuppressionRules`, `optional`

**predictor**`NextAlarmPredictor` or `ProgressionPredictor`, `optional`

**flood_classifier**`FloodClassifier`, `optional`

**recommender**`ActionRecommender`, `optional`

**flood_threshold**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**window**time-like

Flood window and memory of the recent history.

run(*log*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/mlops.html#OnlineAssistant.run)

Process a whole log (replay) and return one row of annotations per event.
