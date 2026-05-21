import unittest

from app.recipe import Recipe, RecipeInput, recipe_prompt


class RecipeSchemaTest(unittest.TestCase):
    def test_recipe_input_accepts_optional_dietary_restrictions(self) -> None:
        recipe_input = RecipeInput(
            ingredient="avocado",
            dietary_restrictions="vegetarian",
        )

        self.assertEqual(recipe_input.ingredient, "avocado")
        self.assertEqual(recipe_input.dietary_restrictions, "vegetarian")

    def test_recipe_serializes_structured_output(self) -> None:
        recipe = Recipe(
            title="Avocado Toast",
            description="A simple vegetarian breakfast.",
            prep_time="5 minutes",
            cook_time="2 minutes",
            servings=1,
            ingredients=["avocado", "bread"],
            instructions=["Toast bread", "Mash avocado", "Assemble"],
        )

        self.assertEqual(
            recipe.model_dump(),
            {
                "title": "Avocado Toast",
                "description": "A simple vegetarian breakfast.",
                "prep_time": "5 minutes",
                "cook_time": "2 minutes",
                "servings": 1,
                "ingredients": ["avocado", "bread"],
                "instructions": ["Toast bread", "Mash avocado", "Assemble"],
            },
        )

    def test_recipe_prompt_uses_explicit_and_default_constraints(self) -> None:
        explicit_prompt = recipe_prompt(
            RecipeInput(
                ingredient="avocado",
                dietary_restrictions="vegetarian",
            )
        )
        default_prompt = recipe_prompt(RecipeInput(ingredient="beans"))

        self.assertIn("Main ingredient: avocado", explicit_prompt)
        self.assertIn("Dietary restrictions: vegetarian", explicit_prompt)
        self.assertIn("Dietary restrictions: none", default_prompt)


if __name__ == "__main__":
    unittest.main()
