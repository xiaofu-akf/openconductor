# Security policy

Please report a potential vulnerability privately to the repository maintainers rather than opening a public issue. Include a minimal reproduction, affected version, and impact.

Security invariants for v0.1: model API keys are loaded from environment variables only; model outputs are parsed as bounded action envelopes; unknown agents are rejected; requested skills require an approval boundary; and no shell, filesystem, browser, or publishing action is executed from an LLM output.
