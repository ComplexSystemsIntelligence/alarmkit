> Cross-correlation of the activation sequences of a and b over lags. A positive lag ell means b follows a by ell bins.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.lagged_correlation.html

# alarmkit.correlation.lagged_correlation

alarmkit.correlation.lagged_correlation(*log*, *a*, *b*, ***, *freq='10s'*, *max_lag=60*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/correlation.html#lagged_correlation)

Cross-correlation of the activation sequences of `a` and `b` over lags.

A positive lag $\ell$ means `b` follows `a` by $\ell$ bins. The location of the maximum estimates the occurrence delay of the pair (Hu, Wang & Chen, 2015), its height the strength of the correlation.

## Examples using `alarmkit.correlation.lagged_correlation`

!

[Which alarms belong together? Similarity maps, clusters and embeddings](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_01_similarity_map.html)

Which alarms belong together? Similarity maps, clusters and embeddings
