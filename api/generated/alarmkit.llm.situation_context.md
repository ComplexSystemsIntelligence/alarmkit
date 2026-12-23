> Collect the evidence about the situation at now (default: end of the log). Every item carries an id (A1, A2 … for alarms, F1 … for similar floods, P1 … for predictions, R1 … for recommendations) that a generated text must cite.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.situation_context.html

# alarmkit.llm.situation_context

alarmkit.llm.situation_context(*log*, *now=None*, ***, *window='30min'*, *mad=None*, *flood_classifier=None*, *flood_library=None*, *predictor=None*, *recommender=None*, *max_alarms=15*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/llm.html#situation_context)

Collect the evidence about the situation at `now` (default: end of the log).

Every item carries an id (`A1`, `A2`… for alarms, `F1`… for similar floods, `P1`… for predictions, `R1`… for recommendations) that a generated text must cite.

## Examples using `alarmkit.llm.situation_context`

!

[All models together: an online assistant and its explanations](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_02_online_assistant.html)

All models together: an online assistant and its explanations
