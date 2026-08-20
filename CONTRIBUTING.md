# Contributing

OpenConductor accepts changes that make multi-model work more predictable, inspectable, and safe. Keep pull requests small and add tests for new action parsing, permissions, provider error handling, or configuration behavior.

Do not commit `.env` files, tokens, private model URLs, captured user prompts, provider responses containing sensitive data, or code that executes arbitrary model-provided commands. A model suggestion is data, not authority.

Run `python -m unittest discover -s test -v` before submitting a change. New provider behaviors must document failure modes and retain the local-first secret policy.
