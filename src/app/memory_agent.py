from __future__ import annotations

from importlib.resources import files
from typing import Any

from pydantic import BaseModel, Field

from app.cvm_chain_adapter import (
    CvmChainPlan,
    CvmChainResponse,
    cvm_chain_request_from_plan,
    run_cvm_chain_request,
)

MEMORY_SYSTEM_PROMPT_PACKAGE = "app.prompts"
MEMORY_SYSTEM_PROMPT_RESOURCE = "memory_system.md"


class MemoryAgentInput(BaseModel):
    words: list[str] = Field(
        default_factory=list,
        description="Trusted current memory bank token chain in read order.",
    )
    request: str = Field(description="Natural-language memory request.")
    limit: int = Field(default=5, ge=1)


class MemoryAgentResponse(BaseModel):
    plan: CvmChainPlan
    result: CvmChainResponse


def memory_system_prompt() -> str:
    return (
        files(MEMORY_SYSTEM_PROMPT_PACKAGE)
        .joinpath(MEMORY_SYSTEM_PROMPT_RESOURCE)
        .read_text(encoding="utf-8")
    )


def memory_request_prompt(input_data: MemoryAgentInput) -> str:
    chain = " ".join(input_data.words) if input_data.words else "<empty>"
    return "\n".join(
        [
            "Current memory bank token chain:",
            chain,
            "",
            f"Default query limit: {input_data.limit}",
            "",
            "User request:",
            input_data.request,
            "",
            "Return one structured CvmChainPlan.",
        ]
    )


async def generate_cvm_chain_plan(ai: Any, input_data: MemoryAgentInput) -> CvmChainPlan:
    result = await ai.generate(
        system=memory_system_prompt(),
        prompt=memory_request_prompt(input_data),
        output_schema=CvmChainPlan,
    )
    plan = result.output
    if not isinstance(plan, CvmChainPlan):
        raise ValueError("Failed to generate a structured memory operation plan.")
    return plan


async def run_memory_agent(ai: Any, input_data: MemoryAgentInput) -> MemoryAgentResponse:
    plan = await generate_cvm_chain_plan(ai, input_data)
    request = cvm_chain_request_from_plan(words=input_data.words, plan=plan)
    return MemoryAgentResponse(
        plan=plan,
        result=run_cvm_chain_request(request),
    )
