"""Typed configuration and event contracts. Never serialize resolved secret values."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Provider:
    """One user-configured OpenAI-compatible model endpoint."""

    id: str
    base_url: str
    model: str
    api_key_env: str


@dataclass(frozen=True)
class Agent:
    """A bounded specialist available to the lead model."""

    id: str
    name: str
    provider_id: str
    instructions: str
    allowed_skills: tuple[str, ...] = ()


@dataclass(frozen=True)
class TeamConfig:
    lead_provider_id: str
    providers: dict[str, Provider]
    agents: dict[str, Agent]
    max_delegations: int = 4


@dataclass(frozen=True)
class RunEvent:
    """Auditable operational event; exclude prompts, secret values, and hidden reasoning."""

    kind: str
    detail: str
    metadata: dict[str, Any] = field(default_factory=dict)
