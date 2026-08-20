# OpenConductor

> Let any OpenAI-compatible chat model conduct a traceable team of specialized agents.

OpenConductor is a local-first runtime for the workflow that most model UIs do not provide: one configured **lead model** interprets a request, delegates bounded work to specialized agents that may use different configured models, then synthesizes an auditable response. The lead model does not need native agent or function-calling support. When native tools are unavailable, the runtime accepts a strict JSON action envelope and executes only actions that are permitted by configuration.

## What is implemented in v0.1

| Capability | Status |
| --- | --- |
| OpenAI-compatible `/chat/completions` client | Implemented |
| Lead-model action envelope (`answer`, `delegate`, `request_skill`) | Implemented |
| Per-agent model selection and skill allow-list | Implemented |
| Dry-run planning with no network calls | Implemented |
| Explicit approval boundary for skills | Implemented; skills are not executed in v0.1 |
| Local secret hygiene | API key values are read from environment variables only |

## Quick start

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .

# No model is contacted. This prints a deterministic plan.
openconductor dry-run examples/pitch-team.json "Create an investor pitch outline for a climate SaaS product"
```

To call a real model, copy `examples/config.example.json`, set the referenced environment variables in your shell, and run `openconductor run ...`. Do not place API keys in configuration files or commit an `.env` file.

## Action envelope

The lead model is prompted to respond with JSON only. The runtime accepts one of these shapes:

```json
{ "type": "answer", "content": "Direct answer for the user." }
{ "type": "delegate", "agent_id": "slide-strategist", "task": "Draft a slide narrative." }
{ "type": "request_skill", "skill_id": "slides.select-template", "input": { "brief": "..." } }
```

Delegation is constrained to registered agents. A skill request is never silently executed: the runtime first verifies that the current agent may request it, then reports an approval-required event unless a trusted skill gateway is configured.

## Architecture

```text
user request → lead model → validated actions → registered agents → evidence bundle → lead synthesis → answer
                         └→ requested skill → permission check → approval boundary
```

Use [Agent Manifest](https://github.com/xiaofu-akf/agent-manifest) to validate portable agent, skill, template, and workflow metadata. This repository consumes a small compatible subset in v0.1; richer manifest loading is planned rather than assumed.

## Security posture

OpenConductor is designed for local execution. It does not host user keys, does not execute shell commands proposed by a model, does not auto-publish material, and does not reveal hidden reasoning. It records operational events such as delegated task, model alias, latency, and permission decision. Treat any third-party model endpoint as an external data processor and choose providers accordingly.

## Development

```bash
python -m unittest discover -s test -v
python -m openconductor.cli dry-run examples/pitch-team.json "Draft an eight-slide pitch deck"
```

## Roadmap

The next milestones are manifest loading, provider streaming, approved skill adapters, template catalog scoring, evaluation cases, and Studio connectivity. The goal is a dependable integration layer, not an unbounded autonomous executor.

## License

MIT. See [LICENSE](LICENSE).
