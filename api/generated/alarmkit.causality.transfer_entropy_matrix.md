> Transfer entropy between all pairs of alarms (long table). With n_surrogates > 0 the source sequence is circularly shifted at random to estimate the distribution under independence;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.transfer_entropy_matrix.html

# alarmkit.causality.transfer_entropy_matrix

alarmkit.causality.transfer_entropy_matrix(*log*, *alarms=None*, ***, *freq='10s'*, *mode='active'*, *k=1*, *lag=1*, *n_surrogates=0*, *min_count=5*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/causality.html#transfer_entropy_matrix)

Transfer entropy between all pairs of alarms (long table).

With `n_surrogates>0` the source sequence is circularly shifted at random to estimate the distribution under independence; `p_value` is the share of surrogates with at least the observed value.

## Examples using `alarmkit.causality.transfer_entropy_matrix`

!

[Cause or coincidence? Transfer entropy and Granger causality](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_03_transfer_entropy.html)

Cause or coincidence? Transfer entropy and Granger causality
