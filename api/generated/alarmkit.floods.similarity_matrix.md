> Pairwise similarity of floods (or any episodes) in [0,1]. method: "sw" (Smith–Waterman score normalised by the shorter sequence), "tsw" (time-weighted Smith–Waterman), "jaccard" (sets of alarms) or "tfidf" (cosine similarity of…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.similarity_matrix.html

# alarmkit.floods.similarity_matrix

alarmkit.floods.similarity_matrix(*X*, *Y=None*, ***, *method='sw'*, *time_scale=300.0*, *max_len=60*, ***sw*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#similarity_matrix)

Pairwise similarity of floods (or any episodes) in $[0,1]$.

`method`: `"sw"` (Smith–Waterman score normalised by the shorter sequence), `"tsw"` (time-weighted Smith–Waterman), `"jaccard"` (sets of alarms) or `"tfidf"` (cosine similarity of the alarm counts weighted by inverse flood frequency, so that alarms present in every flood count little; Ahmed et al., 2013). `max_len` truncates long floods to their first alarms, which carry most of the information about the root cause.
