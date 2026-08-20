import unittest

from openconductor.contracts import Agent, Provider, TeamConfig
from openconductor.runtime import Orchestrator, parse_action


class FakeClient:
    def __init__(self, responses): self.responses = iter(responses)
    def complete(self, provider, messages): return next(self.responses)


def config():
    provider = Provider(id="lead", base_url="https://example.com/v1", model="example", api_key_env="NO_KEY")
    agent = Agent(id="researcher", name="Researcher", provider_id="lead", instructions="Be precise.")
    return TeamConfig(lead_provider_id="lead", providers={"lead": provider}, agents={"researcher": agent})


class RuntimeTests(unittest.TestCase):
    def test_parse_action_accepts_fenced_json(self):
        self.assertEqual(parse_action("```json\n{\"type\": \"answer\", \"content\": \"ok\"}\n```") ["type"], "answer")

    def test_run_delegates_then_synthesizes(self):
        client = FakeClient(["{\"type\":\"delegate\",\"agent_id\":\"researcher\",\"task\":\"Find risks\"}", "Risk notes", "{\"type\":\"answer\",\"content\":\"Final answer\"}"])
        result = Orchestrator(config(), client).run("Assess a plan")
        self.assertEqual(result.answer, "Final answer")
        self.assertIn("delegation.started", [event.kind for event in result.events])

    def test_dry_run_never_calls_client(self):
        result = Orchestrator(config(), FakeClient([])).dry_run("Hello")
        self.assertIn("Dry run", result.answer)


if __name__ == "__main__":
    unittest.main()
