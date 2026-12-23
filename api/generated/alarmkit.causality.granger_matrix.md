> Pairwise Granger causality of process variables. Returns a long table (source, target, F, p_value, significant after a Bonferroni correction at level alpha), sorted by F.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.granger_matrix.html

# alarmkit.causality.granger_matrix

alarmkit.causality.granger_matrix(*X*, *order=2*, *step=1*, *alpha=0.01*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/causality.html#granger_matrix)

Pairwise Granger causality of process variables.

Returns a long table (`source`, `target`, `F`, `p_value`, `significant` after a Bonferroni correction at level `alpha`), sorted by `F`. `step` subsamples the series (use a sampling time close to the dominant time constants of the process).

## Examples using `alarmkit.causality.granger_matrix`

!

[Cause or coincidence? Transfer entropy and Granger causality](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_03_transfer_entropy.html)

Cause or coincidence? Transfer entropy and Granger causality
