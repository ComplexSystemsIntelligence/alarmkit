> Load-based metrics of ISA-18.2 / EEMUA 191. Rates are per operating position: with by="console" the metric is computed per console and the worst console is reported (by=None treats the whole log as one position).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.load_metrics.html

# alarmkit.kpi.load_metrics

alarmkit.kpi.load_metrics(*log*, ***, *by=None*, *flood_threshold=10*, *flood_window='10min'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/kpi.html#load_metrics)

Load-based metrics of ISA-18.2 / EEMUA 191.

Rates are per operating position: with `by="console"` the metric is computed per console and the worst console is reported (`by=None` treats the whole log as one position).

Returns:

[`pandas.Series`](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)

`avg_per_10min`, `avg_per_hour`, `avg_per_day`, `peak_per_10min`, `pct_10min_over_10`, `pct_hours_over_30`, `pct_time_in_flood`, `n_floods`, `top10_share`, `n_annunciated`.
