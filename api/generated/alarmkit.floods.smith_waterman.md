> Local alignment score of two alarm sequences. With time stamps (ta, tb: seconds from the start of each flood) and time_scale the match score is weighted by exp(-lvert t_i-t_jrvert/time_scale), so that the same alarm annunciated…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.smith_waterman.html

# alarmkit.floods.smith_waterman

alarmkit.floods.smith_waterman(*a*, *b*, ***, *match=1.0*, *mismatch=-0.6*, *gap=-0.4*, *ta=None*, *tb=None*, *time_scale=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#smith_waterman)

Local alignment score of two alarm sequences.

With time stamps (`ta`, `tb`: seconds from the start of each flood) and `time_scale` the match score is weighted by $\exp(-\lvert t_i-t_j\rvert/\text{time\_scale})$, so that the same alarm annunciated at a similar stage of the two floods matches better (the time-distance idea of Cheng, Izadi and Chen, 2013).

```
>>> smith_waterman(list("abcd"), list("xbcdy"))
3.0

```
