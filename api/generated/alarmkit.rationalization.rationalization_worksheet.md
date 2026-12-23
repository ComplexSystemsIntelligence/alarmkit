> One row per alarm with the evidence and suggested review actions. Columns: count, share of the load, chatter_index, fleeting_share (<10 s), median_duration_s, max_duration_h, actioned_share, redundant_with (most similar alarm…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.rationalization.rationalization_worksheet.html

# alarmkit.rationalization.rationalization_worksheet

alarmkit.rationalization.rationalization_worksheet(*log*, *mad=None*, ***, *similarity_threshold=0.8*, *chatter_cutoff=0.05*, *stale_hours=24.0*, *action_window='60s'*, *tau=1200.0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/rationalization.html#rationalization_worksheet)

One row per alarm with the evidence and suggested review actions.

Columns: `count`, `share` of the load, `chatter_index`, `fleeting_share` (<10 s), `median_duration_s`, `max_duration_h`, `actioned_share`, `redundant_with` (most similar alarm when the similarity exceeds `similarity_threshold`), `in_mad`, `priority`, `suggestions` and `review_score` (the order of review).

## Examples using `alarmkit.rationalization.rationalization_worksheet`

!

[Where should the rationalisation team start?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_04_rationalization.html)

Where should the rationalisation team start?
