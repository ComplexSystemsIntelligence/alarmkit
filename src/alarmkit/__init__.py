"""alarmkit: data-driven alarm management in Python.

Measure, clean, design, analyse, predict and operate industrial alarm systems
with scikit-learn compatible tools. See https://complexsystemsintelligence.github.io/alarmkit.
"""

__version__ = "1.0.1"

from . import (  # noqa: E402
    causality,
    correlation,
    datasets,
    design,
    diagnosis,
    floods,
    hmi,
    kpi,
    llm,
    mlops,
    operator,
    patterns,
    prediction,
    preprocessing,
    rationalization,
    viz,
)
from .causality import PropagationNetwork, transfer_entropy  # noqa: E402
from .config import ISA_PRIORITY_MATRIX, MasterAlarmDatabase, PlantHierarchy, priority_from_matrix  # noqa: E402
from .correlation import AlarmClusterer, alarm_similarity  # noqa: E402
from .design import AlarmLimitTree, ModeBasedLimits, PCAAlarm  # noqa: E402
from .diagnosis import AlarmFaultClassifier, EmbeddingAnalysis  # noqa: E402
from .floods import EarlyFloodClassifier, FloodClassifier, FloodClusterer, detect_floods, flood_episodes  # noqa: E402
from .hmi import DisplayDesigner  # noqa: E402
from .kpi import KPIReport, isa_benchmark, load_metrics  # noqa: E402
from .log import AlarmLog, Episode, EpisodeSet, to_timedelta  # noqa: E402
from .mlops import KPIDriftMonitor, ModelCard, OnlineAssistant  # noqa: E402
from .operator import ActionRecommender, actionability  # noqa: E402
from .patterns import HierarchicalTemporalMiner, MultiTemporalMiner, SuppressionRules  # noqa: E402
from .prediction import AlarmForecaster, LSTMSequenceClassifier, NextAlarmPredictor, ProgressionPredictor  # noqa: E402
from .preprocessing import (  # noqa: E402
    BagOfAlarms,
    ChatterFilter,
    DelayTimerFilter,
    DurationFilter,
    FloodSegmenter,
    TraceSegmenter,
)

__all__ = [
    "__version__", "AlarmLog", "Episode", "EpisodeSet", "MasterAlarmDatabase", "PlantHierarchy", "to_timedelta",
    "priority_from_matrix", "ISA_PRIORITY_MATRIX",
    "KPIReport", "isa_benchmark", "load_metrics", "ChatterFilter", "DurationFilter", "DelayTimerFilter",
    "TraceSegmenter", "FloodSegmenter", "BagOfAlarms", "AlarmLimitTree", "PCAAlarm", "ModeBasedLimits",
    "AlarmClusterer", "alarm_similarity", "PropagationNetwork", "transfer_entropy", "MultiTemporalMiner",
    "HierarchicalTemporalMiner", "SuppressionRules", "detect_floods", "flood_episodes", "FloodClassifier",
    "FloodClusterer", "EarlyFloodClassifier", "NextAlarmPredictor", "ProgressionPredictor", "AlarmForecaster",
    "LSTMSequenceClassifier", "AlarmFaultClassifier", "EmbeddingAnalysis", "ActionRecommender", "actionability",
    "KPIDriftMonitor", "ModelCard", "OnlineAssistant", "DisplayDesigner",
    "causality", "correlation", "datasets", "design", "diagnosis", "floods", "hmi", "kpi", "llm", "mlops", "operator",
    "patterns", "prediction", "preprocessing", "rationalization", "viz",
]
