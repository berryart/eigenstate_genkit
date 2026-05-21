from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class RecipeInput(BaseModel):
    ingredient: str = Field(description="Main ingredient or cuisine type")
    dietary_restrictions: Optional[str] = Field(
        default=None,
        description="Any dietary restrictions",
    )


class Recipe(BaseModel):
    title: str
    description: str
    prep_time: str
    cook_time: str
    servings: int
    ingredients: list[str]
    instructions: list[str]


def recipe_prompt(input_data: RecipeInput) -> str:
    dietary_restrictions = input_data.dietary_restrictions or "none"
    return f"""Create a recipe with the following requirements:
Main ingredient: {input_data.ingredient}
Dietary restrictions: {dietary_restrictions}"""
