"""Safe, small orchestration loop for OpenAI-compatible chat endpoints."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Callable, Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .contracts import Agent, Provider, RunEvent, TeamConfig


class ChatClient(Protocol):
    def complete(self, provider: Provider, messages: list[dict[str, str]]) -> str: ...


class OpenAICompatibleClient:
    """Minimal client for a user-selected `/chat/completions` endpoint."""

    def complete(self, provider: Provider, messages: list[dict[str, str]]) -> str:
        api_key = os.environ.get(provider.api_key_env)
        if not api_key:
            raise RuntimeError(f"Missing API key in environment variable: {provider.api_key_env}")
        url = provider.base_url.rstrip("/") + "/chat/completions"
        payload = json.dumps({"model": provider.model, "messages": messages, "temperature": 0.2}).encode()
        request = Request(url, data=payload, headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}, method="POST")
        try:
            with urlopen(request, timeout=60) as response:
                data = json.loads(response.read().decode())
        except HTTPError as error:
            raise RuntimeError(f"Provider returned HTTP {error.code}") from error
        except URLError as error:
            raise RuntimeError(f"Provider could not be reached: {error.reason}") from error
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise RuntimeError("Provider response does not contain choices[0].message.content") from error


def parse_action(raw: str) -> dict[str, object]:
    """Parse a single JSON action; reject prose and unknown action types."""
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    try:
        action = json.loads(cleaned)
    except json.JSONDecodeError as error:
        raise ValueError("Lead model did not return a JSON action envelope") from error
    if not isinstance(action, dict) or action.get("type") not in {"answer", "delegate", "request_skill"}:
        raise ValueError("Unsupported action type")
    return action


LEAD_SYSTEM = """You are the lead conductor of a bounded agent team. Respond with exactly one JSON object and no markdown.
Allowed actions: {\"type\":\"answer\",\"content\":string}; {\"type\":\"delegate\",\"agent_id\":string,\"task\":string}; {\"type\":\"request_skill\",\"skill_id\":string,\"input\":object}.
Delegate only to listed agents. Never invent tools, keys, URLs, or permissions. Prefer direct answers when collaboration adds no value."""


@dataclass
class RunResult:
    answer: str
    events: list[RunEvent]


class Orchestrator:
    def __init__(self, config: TeamConfig, client: ChatClient):
        self.config, self.client = config, client

    def dry_run(self, request: str) -> RunResult:
        agents = ", ".join(sorted(self.config.agents)) or "none"
        events = [
            RunEvent("run.created", "Dry run created; no provider was contacted."),
            RunEvent("lead.ready", "Lead provider selected.", {"provider": self.config.lead_provider_id}),
            RunEvent("delegation.available", "Registered specialists are available.", {"agents": agents}),
            RunEvent("approval.boundary", "Skills require explicit approval before execution."),
        ]
        return RunResult(answer=f"Dry run ready for: {request}", events=events)

    def run(self, request: str) -> RunResult:
        events: list[RunEvent] = [RunEvent("run.created", "Run created.")]
        lead = self._provider(self.config.lead_provider_id)
        available = "\n".join(f"- {agent.id}: {agent.name}; skills={','.join(agent.allowed_skills) or 'none'}" for agent in self.config.agents.values())
        action = self._ask(lead, [{"role": "system", "content": LEAD_SYSTEM + "\nAgents:\n" + available}, {"role": "user", "content": request}], events, "lead.action")
        evidence: list[str] = []
        for _ in range(self.config.max_delegations):
            if action["type"] == "answer":
                return RunResult(answer=str(action.get("content", "")), events=events)
            if action["type"] == "request_skill":
                skill_id = str(action.get("skill_id", ""))
                events.append(RunEvent("skill.approval_required", "Skill request was not executed automatically.", {"skill_id": skill_id}))
                evidence.append(f"Requested skill `{skill_id}` awaits explicit approval.")
            elif action["type"] == "delegate":
                agent = self.config.agents.get(str(action.get("agent_id", "")))
                if not agent:
                    events.append(RunEvent("delegation.rejected", "Lead requested an unregistered agent."))
                else:
                    evidence.append(self._delegate(agent, str(action.get("task", "")), events))
            synthesis_prompt = "User request:\n" + request + "\n\nAgent evidence:\n" + "\n\n".join(evidence) + "\n\nReturn one JSON action."
            action = self._ask(lead, [{"role": "system", "content": LEAD_SYSTEM + "\nAgents:\n" + available}, {"role": "user", "content": synthesis_prompt}], events, "lead.synthesis")
        events.append(RunEvent("run.limit_reached", "Maximum delegation loop reached."))
        return RunResult(answer="The team reached its delegation limit before producing a final answer.", events=events)

    def _delegate(self, agent: Agent, task: str, events: list[RunEvent]) -> str:
        provider = self._provider(agent.provider_id)
        events.append(RunEvent("delegation.started", "Specialist task started.", {"agent_id": agent.id, "provider": provider.id}))
        result = self._complete_text(provider, [{"role": "system", "content": agent.instructions + "\nYou may only recommend these skills: " + ", ".join(agent.allowed_skills)}, {"role": "user", "content": task}], events, "delegation.completed")
        return f"{agent.name} ({agent.id}) said:\n{result}"

    def _ask(self, provider: Provider, messages: list[dict[str, str]], events: list[RunEvent], event_kind: str) -> dict[str, object]:
        return parse_action(self._complete_text(provider, messages, events, event_kind))

    def _complete_text(self, provider: Provider, messages: list[dict[str, str]], events: list[RunEvent], event_kind: str) -> str:
        started = time.monotonic()
        raw = self.client.complete(provider, messages)
        events.append(RunEvent(event_kind, "Provider response received.", {"provider": provider.id, "latency_ms": round((time.monotonic() - started) * 1000)}))
        return raw

    def _provider(self, provider_id: str) -> Provider:
        try:
            return self.config.providers[provider_id]
        except KeyError as error:
            raise RuntimeError(f"Unknown provider: {provider_id}") from error
