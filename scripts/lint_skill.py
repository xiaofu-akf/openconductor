"""Validate the OpenConductor skill structure without executing providers or skills."""

from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "SKILL.md",
    "references/routing.md",
    "references/agent-team-workflow.md",
    "references/presentation-workflow.md",
    "references/website-workflow.md",
    "references/safety-and-provenance.md",
    "templates/provider-config.example.json",
    "templates/agent-catalog.json",
    "templates/ppt-catalog.json",
    "templates/site-catalog.json",
]


def check_catalog(name: str, required_fields: set[str]) -> list[str]:
    errors: list[str] = []
    data = json.loads((ROOT / "templates" / name).read_text())
    for index, entry in enumerate(data.get("templates", data.get("roles", []))):
        missing = required_fields - set(entry)
        if missing:
            errors.append(f"{name}[{index}] missing {', '.join(sorted(missing))}")
    return errors


def main() -> int:
    errors = [f"missing {path}" for path in REQUIRED if not (ROOT / path).exists()]
    text = (ROOT / "SKILL.md").read_text()
    if "TODO" in text or len(text.splitlines()) > 500:
        errors.append("SKILL.md contains TODO text or exceeds 500 lines")
    try:
        errors += check_catalog("agent-catalog.json", {"id", "purpose", "allowed_skills", "accepts", "produces", "evaluation"})
        for catalog in ("ppt-catalog.json", "site-catalog.json"):
            errors += check_catalog(catalog, {"id", "source_url", "source_revision", "license_spdx", "license_evidence_url", "redistribution_mode", "asset_audit_status", "reviewed_at"})
    except (OSError, json.JSONDecodeError) as error:
        errors.append(str(error))
    if errors:
        print("Skill validation failed:")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print("OpenConductor skill structure is valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
