# Agent team workflow

## Build a team

Choose roles from `templates/agent-catalog.json` by **task**, not by persona novelty. Every role must receive a bounded handoff. The Lead is not another content producer: it resolves scope, conflicts, approvals, and final quality.

### Standard teams

| Scenario | Roles | Sequence |
| --- | --- | --- |
| Research-backed recommendation | researcher, skeptic, editor | research and skepticism in parallel → editor → Lead |
| Product concept | product strategist, UX critic, technical architect | strategy → architecture and UX review → Lead |
| Delivery review | maker, verifier | maker → verifier → Lead |
| Cross-format campaign | campaign strategist, slide strategist, web information architect, reviewer | strategy → PPT and website branches → reviewer → Lead |

## Delegate safely

Specialists may recommend only their catalog-listed skills. They may not publish content, purchase, send messages, install software, expose secrets, or contact external services unless the user explicitly approves at the time of action.

Ask specialists to return structured, concise evidence: assumptions, recommendations, risks, sources, and artifact references. The Lead must compare outputs and resolve disagreements; never majority-vote factual claims without checking evidence.

## Model handoff

Use a user-configured provider alias per role when present. If no compatible provider exists, keep the role logical and execute it with the Lead model; disclose that the role is a structured pass, not a separate external model. When a model returns invalid structured output, retry once with the required contract, then fail over or continue with an explicit limitation.
