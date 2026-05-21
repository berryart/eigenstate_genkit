import asyncio
import unittest

from app.cvm_chain_adapter import CvmChainPlan
from app.memory_agent import (
    MemoryAgentInput,
    generate_cvm_chain_plan,
    memory_request_prompt,
    memory_system_prompt,
    run_memory_agent,
)


class _GenerateResult:
    def __init__(self, output: CvmChainPlan) -> None:
        self.output = output


class _FakeAi:
    def __init__(self, output: CvmChainPlan) -> None:
        self.output = output
        self.calls = []

    async def generate(self, **kwargs):
        self.calls.append(kwargs)
        return _GenerateResult(self.output)


class MemoryAgentPromptTest(unittest.TestCase):
    def test_memory_system_prompt_is_loaded_from_request_time_doc(self) -> None:
        prompt = memory_system_prompt()

        self.assertIn("What A Memory Record Is", prompt)
        self.assertIn("operation=\"append_clause\"", prompt)
        self.assertIn("operation=\"similar_query\"", prompt)
        self.assertIn("operation=\"strict_query\"", prompt)

    def test_request_prompt_includes_current_chain_and_user_request(self) -> None:
        prompt = memory_request_prompt(
            MemoryAgentInput(
                words=["ветер", "дул", "камень"],
                request="what connects ветер and камень?",
            )
        )

        self.assertIn("ветер дул камень", prompt)
        self.assertIn("what connects ветер and камень?", prompt)

    def test_plan_generation_uses_system_prompt_doc_at_request_time(self) -> None:
        ai = _FakeAi(
            CvmChainPlan(
                operation="strict_query",
                payload={
                    "query": {
                        "tokens": [
                            {"text": "ветер", "kind": "noun"},
                            {"hole": True, "kinds": ["verb"]},
                            {"text": "камень", "kind": "noun"},
                        ]
                    }
                },
            )
        )

        plan = asyncio.run(
            generate_cvm_chain_plan(
                ai,
                MemoryAgentInput(
                    words=["ветер", "дул", "камень"],
                    request="what verb connects ветер and камень?",
                ),
            )
        )

        self.assertEqual(plan.operation, "strict_query")
        self.assertEqual(ai.calls[0]["system"], memory_system_prompt())
        self.assertIs(ai.calls[0]["output_schema"], CvmChainPlan)

    def test_memory_agent_executes_plan_against_trusted_input_words(self) -> None:
        ai = _FakeAi(
            CvmChainPlan(
                operation="strict_query",
                payload={
                    "query": {
                        "tokens": [
                            {"text": "ветер", "kind": "noun"},
                            {"hole": True, "kinds": ["verb"]},
                            {"text": "камень", "kind": "noun"},
                        ]
                    }
                },
            )
        )

        response = asyncio.run(
            run_memory_agent(
                ai,
                MemoryAgentInput(
                    words=["ветер", "дул", "камень"],
                    request="what verb connects ветер and камень?",
                ),
            )
        )

        self.assertEqual(response.result.words, ["ветер", "дул", "камень"])
        self.assertIn("?1(verb)=дул", response.result.message)


if __name__ == "__main__":
    unittest.main()
