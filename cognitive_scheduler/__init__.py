"""Cognitive-Aware Task Scheduler Package"""

__version__ = "1.0.0"
__author__ = "Cognitive Scheduler Team"

from .pipeline.main_orchestrator import run_scheduler

__all__ = ["run_scheduler"]
