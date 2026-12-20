"""Adaptive execution utilities for spaCy pipelines.

The runtime is opt-in: it wraps ``Language.pipe`` and never patches spaCy
globals or changes the default pipeline behaviour.
"""
from .runtime import AdaptiveRuntime, RuntimeConfig
from .cache import SemanticCache
from .planner import PipelinePlanner
from .scheduler import AdaptiveBatchScheduler
from .boundary import BoundaryManager
from .faults import FaultTolerantEngine
from .attribution import PerformanceAttributor
from .memory import MemoryController

__all__ = ["AdaptiveRuntime", "RuntimeConfig", "SemanticCache", "PipelinePlanner",
           "AdaptiveBatchScheduler", "BoundaryManager", "FaultTolerantEngine",
           "PerformanceAttributor", "MemoryController"]
