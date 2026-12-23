> Read the VAM alarm-flood sequence dataset (Chen & Hu, IEEE DataPort, doi:10.21227/031m-r471). The dataset holds historical alarm floods of a vinyl-acetate-monomer simulation with their root causes;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_vam_floods.html

# alarmkit.datasets.load_vam_floods

alarmkit.datasets.load_vam_floods(*path*, ***, *sequence='SequenceID'*, *time='Time'*, *alarm='Alarm'*, *label='RootCause'*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/loaders.html#load_vam_floods)

Read the VAM alarm-flood sequence dataset (Chen & Hu, IEEE DataPort, doi:10.21227/031m-r471).

The dataset holds historical alarm floods of a vinyl-acetate-monomer simulation with their root causes; it must be downloaded by the user. The file is read as a long table (one alarm per row) and grouped into an `EpisodeSet` labelled with the root cause. Column names are mapped with the keyword arguments.
