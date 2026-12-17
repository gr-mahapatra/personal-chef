
from pathlib import Path
import json

from dotenv import load_dotenv
from tavily import TavilyClient
from langchain.tools import tool

from recipe_images import find_best_recipe_image


# -------------------------------------------------
# Environment configuration
# -------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[2]

load_dotenv(ROOT_DIR / ".env")

tavily = TavilyClient()


# -------------------------------------------------
# Recipe Search Tool
# -------------------------------------------------

@tool
def search_recipes(ingredients: str) -> str:
    """
    Search for recipes using available kitchen ingredients.

    Returns recipe titles, descriptions, source URLs,
    and visually validated recipe image URLs.
    """

    query = (
        f"Recipes using {ingredients}. "
        "Find actual recipe webpages with cooking instructions."
    )

    # Step 1: Search for recipe webpages using Tavily.
    response = tavily.search(
        query=query,
        search_depth="basic",
        max_results=5,
    )

    recipes = []

    # Step 2: Process each recipe webpage.
    for result in response.get("results", []):

        title = result.get("title", "Recipe")
        page_url = result.get("url", "")

        description = result.get("content", "")[:700]

        image_url = None
        image_source = None
        image_confidence = 0
        image_reason = None

        # Step 3: Extract and visually validate recipe images.
        if page_url:

            try:
                image_result = find_best_recipe_image(
                    recipe_name=title,
                    page_url=page_url,
                    max_checks=3,
                )

                if image_result.get("success"):

                    image_url = image_result.get("image_url")
                    image_source = image_result.get("source")
                    image_confidence = image_result.get(
                        "confidence", 0
                    )
                    image_reason = image_result.get("reason")

            except Exception as error:

                # Image extraction failure should not
                # prevent the recipe from being returned.
                print(
                    f"Image processing failed for {title}: {error}"
                )

        # Step 4: Build structured recipe information.
        recipes.append({
            "title": title,
            "url": page_url,
            "description": description,
            "image_url": image_url,
            "image_source": image_source,
            "image_confidence": image_confidence,
            "image_reason": image_reason,
        })

    # Step 5: Return the structured results.
    output = {
        "recipes": recipes
    }

    return json.dumps(
        output,
        ensure_ascii=False
    )
