# Intent routing

Classify the request before selecting any role or resource. When a request matches more than one row, use the most concrete deliverable route; for example, “make a site and a launch deck” begins with an `agent-team` that contains both the website and PPT subflows.

| Route | Trigger signals | Default team | Deliverable |
| --- | --- | --- |
| `chat` | Explanation, rewrite, small analysis, conversation, a single bounded decision. | Lead only. Add one critic only for consequential ambiguity. | Direct response. |
| `ppt` | PPT, slides, deck, pitch, presentation, keynote, report deck. | Slide strategist, template librarian, delivery reviewer. | Storyboard, selected template record, presentation artifact if the host supports it. |
| `website` | Website, landing page, UI, dashboard, web app, page design. | Product brief, information architect, web builder, quality reviewer. | Architecture, selected template record, source project or implementation plan. |
| `agent-team` | Explicitly asks for multiple agents/models/roles, requires parallel disciplines, combines deliverables, or needs a review loop. | Lead plus 2–4 catalog roles. | Reconciled final answer plus execution summary. |

## Collaboration threshold

Do not delegate when a role would only restate what the Lead can do in one pass. Delegate when at least one of the following is true: distinct domain expertise is needed; multiple independent viewpoints reduce error; an approved tool must be used; one artifact needs a separate reviewer; or two streams can genuinely run in parallel.

Use a maximum of four specialists unless the user explicitly requests more. If a role fails, do not silently fabricate its output. Mark the failure, use a bounded fallback, and continue only if the remaining result is useful.
