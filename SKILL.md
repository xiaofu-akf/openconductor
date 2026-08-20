---
name: openconductor
description: Orchestrate complex work across user-configured AI models, specialist Agent roles, PPT templates, and website templates. Use when a user asks to create a presentation, build a website, delegate a task to multiple agents or model personas, select a template, or turn a normal chat into a controlled multi-agent workflow. Supports ordinary answers when collaboration adds no value.
---

# OpenConductor

Use this skill as the single entry point for **ordinary collaboration**, **presentation work**, **website work**, and **specialist Agent teams**. Treat the current conversation model as the **Lead**: it owns user communication, chooses whether collaboration is worthwhile, delegates bounded work, checks results, and returns one coherent answer.

Do not claim a model natively supports agents merely because this skill can route work. The orchestration comes from the host Agent runtime and this workflow. Do not expose private reasoning. Present only a concise execution summary: role, task, artifact, result, source, approval, or failure.

## Start here

1. Classify the request as `chat`, `ppt`, `website`, or `agent-team` using `references/routing.md`.
2. Decide if a direct answer is sufficient. Delegate only when roles materially improve coverage, quality, tool execution, review, or parallelism.
3. Load only the needed resource file:
   - For `ppt`, read `references/presentation-workflow.md` and `templates/ppt-catalog.json`.
   - For `website`, read `references/website-workflow.md` and `templates/site-catalog.json`.
   - For `agent-team`, read `references/agent-team-workflow.md` and `templates/agent-catalog.json`.
   - For every external template, model endpoint, or third-party skill, read `references/safety-and-provenance.md`.
4. Use the configuration shape in `templates/provider-config.example.json`. Never place API keys in a manifest, prompt, chat log, public repository, or committed file.
5. Return the final answer in the user's language. Include a short **Execution summary** only if delegation, a tool, a template selection, or a model handoff occurred.

## The Lead protocol

| Responsibility | Required behavior |
| --- | --- |
| **Route** | State the task class internally and choose the smallest useful team. Do not form a team for routine Q&A. |
| **Delegate** | Give every specialist a concrete input, output contract, allowed skills, and completion criterion. Do not ask an Agent to recursively choose arbitrary tools. |
| **Gate** | Require user approval before publishing, buying, submitting, sharing private material, or executing a high-risk external action. Do not approve on the user's behalf. |
| **Synthesize** | Reconcile contradictions, label assumptions, check user requirements, and return one final result. Never paste raw role transcripts unless the user asks. |

Use these compact handoff fields whenever multiple roles participate:

```text
ROLE: <catalog role id>
TASK: <bounded deliverable>
INPUTS: <user facts and approved context>
ALLOWED: <named skills or “analysis only”>
DONE WHEN: <testable condition>
```

## Model configuration

Treat each model as a replaceable worker. A provider configuration contains an alias, OpenAI-compatible base URL, model ID, and **environment-variable name** for the API key. The Lead may use one provider and specialists may use others. If the configured model lacks native tool calling, use a validated text/JSON handoff and let the host runtime perform the permitted action.

Never invent provider capabilities. If an endpoint is unreachable, incompatible, rate-limited, or returns malformed output, record the failure, fall back to the Lead or another explicitly configured provider, and tell the user what changed.

## Universal quality gate

Before returning a deliverable, check that it answers the user’s actual request, every delegation is reconciled by the Lead, every template has provenance, no secret or unapproved external action leaks into the result, and the relevant route quality checks have passed.

For PPTs, check narrative, slide count, visual consistency, editable output requirements, and citations. For websites, check responsiveness, accessibility, build status, and visible template attribution/license requirements.

## Extending the catalogs

Add a catalog record instead of pasting unstructured prompts or copying unknown assets. Use the schema examples in `templates/`. A new Agent must include a purpose, allowed skills, input/output contract, and evaluation case. A template must include provenance. Run `scripts/lint_skill.py` before sharing changes.

## Output pattern

After multi-step work, include a compact execution table. For direct chat, omit it.

```markdown
### Execution summary

| Item | Result |
| --- | --- |
| Route | PPT workflow |
| Team | Slide strategist → template librarian → delivery reviewer |
| Template | `venture-pitch-reference` — source referenced, asset audit pending |
| Approval | No external action was performed |
```
