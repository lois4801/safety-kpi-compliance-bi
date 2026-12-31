"""Synthetic safety Key Performance Indicator (KPI) and contractor compliance Business Intelligence (BI) package."""

from .engine import classify_sclm, downline_ids, rate, run_pipeline
from .generator import generate_all
from .schemas import PipelineReport, SafetyKpiResult, SclmClass

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "PipelineReport",
    "SafetyKpiResult",
    "SclmClass",
    "classify_sclm",
    "downline_ids",
    "generate_all",
    "rate",
    "run_pipeline",
]
