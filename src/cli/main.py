from __future__ import annotations

import os
import sys
from typing import Any

from app.app import (
    create_genkit_app,
    define_cvm_chain_flow,
    define_memory_agent_flow,
    define_recipe_generator_flow,
)
from app.recipe import RecipeInput


async def run_sample(recipe_generator_flow: Any, argv: list[str]) -> None:
    recipe = await recipe_generator_flow(
        RecipeInput(
            ingredient=argv[1] if len(argv) > 1 else "avocado",
            dietary_restrictions="vegetarian",
        )
    )
    print(recipe.model_dump_json(indent=2))


def main() -> None:
    if not os.getenv("GEMINI_API_KEY"):
        print("Set GEMINI_API_KEY before running the sample flow.", file=sys.stderr)
        if os.getenv("GENKIT_ENV") != "dev":
            raise SystemExit(64)
        return

    ai = create_genkit_app()
    define_cvm_chain_flow(ai)
    define_memory_agent_flow(ai)
    recipe_generator_flow = define_recipe_generator_flow(ai)
    ai.run_main(run_sample(recipe_generator_flow, sys.argv))
