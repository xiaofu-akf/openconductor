"""Local-first orchestration primitives for OpenConductor."""

from .contracts import Agent, Provider, RunEvent, TeamConfig
from .runtime import Orchestrator, OpenAICompatibleClient

__all__ = ["Agent", "Provider", "RunEvent", "TeamConfig", "Orchestrator", "OpenAICompatibleClient"]
__version__ = "0.1.0"
