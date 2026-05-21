from __future__ import annotations

import os
from typing import Any

from app.cvm_chain_adapter import (
    CvmChainRequest,
    CvmChainResponse,
    run_cvm_chain_request,
)
from app.memory_agent import MemoryAgentInput, MemoryAgentResponse, run_memory_agent
from app.recipe import Recipe, RecipeInput, recipe_prompt

DEFAULT_MODEL = "googleai/gemini-3.5-flash"


def require_gemini_api_key(env: dict[str, str] | None = None) -> str:
    source = env if env is not None else os.environ
    api_key = source.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Set GEMINI_API_KEY before running the sample flow.")
    return api_key


def create_genkit_app(env: dict[str, str] | None = None) -> Any:
    source = env if env is not None else os.environ
    api_key = require_gemini_api_key(source)

    from genkit import Genkit
    from genkit.plugins.google_genai import GoogleAI

    return Genkit(
        plugins=[GoogleAI(api_key=api_key)],
        model=source.get("GENKIT_MODEL", DEFAULT_MODEL),
    )


async def generate_recipe(ai: Any, input_data: RecipeInput) -> Recipe:
    result = await ai.generate(
        prompt=recipe_prompt(input_data),
        output_schema=Recipe,
    )
    recipe = result.output
    if not isinstance(recipe, Recipe):
        raise ValueError("Failed to generate a structured recipe.")
    return recipe


def define_recipe_generator_flow(ai: Any) -> Any:
    @ai.flow()
    async def recipe_generator_flow(input_data: RecipeInput) -> Recipe:
        return await generate_recipe(ai, input_data)

    return recipe_generator_flow


def define_cvm_chain_flow(ai: Any) -> Any:
    @ai.flow()
    async def cvm_chain_flow(input_data: CvmChainRequest) -> CvmChainResponse:
        return run_cvm_chain_request(input_data)

    return cvm_chain_flow


def define_memory_agent_flow(ai: Any) -> Any:
    @ai.flow()
    async def memory_agent_flow(input_data: MemoryAgentInput) -> MemoryAgentResponse:
        return await run_memory_agent(ai, input_data)

    return memory_agent_flow
