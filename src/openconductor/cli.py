"""Command line entry points; keep secrets in environment variables, never config files."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .contracts import Agent, Provider, TeamConfig
from .runtime import OpenAICompatibleClient, Orchestrator


def load_team(path: str) -> TeamConfig:
    data = json.loads(Path(path).read_text())
    providers = {item["id"]: Provider(**item) for item in data["providers"]}
    agents = {item["id"]: Agent(**{**item, "allowed_skills": tuple(item.get("allowed_skills", []))}) for item in data["agents"]}
    return TeamConfig(lead_provider_id=data["lead_provider_id"], providers=providers, agents=agents, max_delegations=data.get("max_delegations", 4))


def print_result(result) -> None:
    print(result.answer)
    print("\nEvents:")
    for event in result.events:
        metadata = f" {json.dumps(event.metadata)}" if event.metadata else ""
        print(f"- {event.kind}: {event.detail}{metadata}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="openconductor", description="Local-first multi-model orchestration.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("dry-run", "run"):
        command = sub.add_parser(name)
        command.add_argument("team", help="Path to team JSON configuration")
        command.add_argument("request", help="User request")
    args = parser.parse_args()
    orchestrator = Orchestrator(load_team(args.team), OpenAICompatibleClient())
    print_result(orchestrator.dry_run(args.request) if args.command == "dry-run" else orchestrator.run(args.request))


if __name__ == "__main__":
    main()
