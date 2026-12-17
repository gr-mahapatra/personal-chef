
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
import json
import requests

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    )
}


def extract_jsonld_recipes(soup):
    """
    Extract Recipe objects from JSON-LD structured data.
    Supports individual Recipe objects and @graph structures.
    """

    recipes = []

    def find_recipes(data):
        if isinstance(data, list):
            for item in data:
                find_recipes(item)

        elif isinstance(data, dict):
            schema_type = data.get("@type", [])

            if isinstance(schema_type, str):
                schema_type = [schema_type]

            if "Recipe" in schema_type:
                recipes.append(data)

            # Inspect nested structures such as @graph.
            for value in data.values():
                if isinstance(value, (dict, list)):
                    find_recipes(value)

    for script in soup.find_all(
        "script",
        type="application/ld+json"
    ):
        try:
            data = json.loads(script.string or script.get_text())
            find_recipes(data)

        except (json.JSONDecodeError, TypeError):
            continue

    return recipes


def extract_image_urls(image_data):
    """
    Extract image URLs from different JSON-LD image formats.
    """

    urls = []

    if isinstance(image_data, str):
        urls.append(image_data)

    elif isinstance(image_data, list):
        for item in image_data:
            urls.extend(extract_image_urls(item))

    elif isinstance(image_data, dict):
        # Common schema.org formats.
        for key in ["url", "contentUrl", "@id"]:
            value = image_data.get(key)

            if isinstance(value, str):
                urls.append(value)

    return urls


def normalize_image_url(url, page_url):
    """
    Convert relative image URLs into absolute URLs.
    """

    if not isinstance(url, str):
        return None

    url = url.strip()

    if not url or url.startswith("data:"):
        return None

    absolute_url = urljoin(page_url, url)

    parsed = urlparse(absolute_url)

    if parsed.scheme not in ("http", "https"):
        return None

    return absolute_url


def extract_recipe_images(page_url, max_images=8):
    """
    Extract recipe-related images from a webpage.

    Priority:
    1. JSON-LD Recipe image
    2. Open Graph image
    3. Twitter image
    4. Embedded HTML images

    Returns recipe metadata and candidate image URLs.
    """

    try:
        response = requests.get(
            page_url,
            headers=HEADERS,
            timeout=20
        )

        response.raise_for_status()

    except requests.RequestException as error:
        return {
            "success": False,
            "error": str(error),
            "page_url": page_url,
            "recipe_title": None,
            "candidates": []
        }

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    page_title = (
        soup.title.get_text(strip=True)
        if soup.title else None
    )

    candidates = []
    seen_urls = set()

    

    def add_candidate(url, source, alt=None):
        if len(candidates) >= max_images:
            return

        image_url = normalize_image_url(url, page_url)

        if not image_url or image_url in seen_urls:
            return

        seen_urls.add(image_url)

        candidates.append({
            "url": image_url,
            "source": source,
            "alt": alt
        })

    # -------------------------------------------------
    # 1. JSON-LD Recipe images
    # -------------------------------------------------

    recipes = extract_jsonld_recipes(soup)

    recipe_title = None

    for recipe in recipes:

        if not recipe_title:
            recipe_title = recipe.get("name")

        image_data = recipe.get("image", [])

        image_urls = extract_image_urls(image_data)

        for image_url in image_urls:
            add_candidate(
                image_url,
                source="jsonld_recipe"
            )

    # -------------------------------------------------
    # 2. Open Graph image
    # -------------------------------------------------

    og_image = soup.find(
        "meta",
        property="og:image"
    )

    if og_image:
        add_candidate(
            og_image.get("content"),
            source="open_graph"
        )

    # -------------------------------------------------
    # 3. Twitter image
    # -------------------------------------------------

    twitter_image = soup.find(
        "meta",
        attrs={"name": "twitter:image"}
    )

    if twitter_image:
        add_candidate(
            twitter_image.get("content"),
            source="twitter"
        )

    # -------------------------------------------------
    # 4. Images embedded in the webpage
    # -------------------------------------------------

    for img in soup.find_all("img"):

        image_url = (
            img.get("src")
            or img.get("data-src")
            or img.get("data-lazy-src")
        )

        # Some websites store the actual image in srcset.
        if not image_url and img.get("srcset"):
            image_url = img.get("srcset").split(",")[-1].strip().split(" ")[0]

        if image_url:
            add_candidate(
                image_url,
                source="html_image",
                alt=img.get("alt")
            )

        if len(candidates) >= max_images:
            break

    return {
        "success": True,
        "page_url": page_url,
        "page_title": page_title,
        "recipe_title": recipe_title,
        "candidates": candidates
    }



def validate_recipe_image(recipe_name, image_url):
    """
    Use a vision-capable LLM to check whether an image
    visually matches the requested recipe.
    """

    load_dotenv()

    llm = ChatOpenAI(
        model="gpt-6-luna"
    )

    prompt = f"""
    You are validating food photographs for a recipe application.

    Requested recipe: {recipe_name}

    Examine the supplied image carefully.

    Determine whether it visually depicts the requested recipe.

    Reject:
    - Unrelated food dishes
    - Logos and icons
    - Screenshots and text-only images
    - Illustrations and graphics
    - Placeholder images
    - Images where the food cannot be identified

    Return ONLY valid JSON in this format:

    {{
        "is_match": true,
        "confidence": 0.95,
        "reason": "The image shows paneer cubes and green peas in tomato gravy."
    }}

    Confidence must be between 0 and 1.
    Be conservative. If uncertain, return is_match as false.
    """

    try:
        response = llm.invoke([
            HumanMessage(
                content=[
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_url
                        }
                    }
                ]
            )
        ])

        import json

        result = json.loads(response.content)

        return {
            "success": True,
            "is_match": bool(result.get("is_match", False)),
            "confidence": float(result.get("confidence", 0)),
            "reason": result.get("reason", "")
        }

    except Exception as error:
        return {
            "success": False,
            "is_match": False,
            "confidence": 0,
            "reason": str(error)
        }



def find_best_recipe_image(recipe_name, page_url, max_checks=3):
    """
    Extract and visually validate recipe images.
    Returns the first sufficiently confident visual match.
    """

    extraction = extract_recipe_images(
        page_url,
        max_images=8
    )

    if not extraction["success"]:
        return {
            "success": False,
            "image_url": None,
            "reason": extraction["error"]
        }

    checked_images = []

    for candidate in extraction["candidates"][:max_checks]:

        validation = validate_recipe_image(
            recipe_name,
            candidate["url"]
        )

        checked_images.append({
            "url": candidate["url"],
            "source": candidate["source"],
            "validation": validation
        })

        if (
            validation["success"]
            and validation["is_match"]
            and validation["confidence"] >= 0.85
        ):
            return {
                "success": True,
                "image_url": candidate["url"],
                "source": candidate["source"],
                "confidence": validation["confidence"],
                "reason": validation["reason"],
                "checked_images": checked_images
            }

    return {
        "success": True,
        "image_url": None,
        "source": None,
        "confidence": 0,
        "reason": "No sufficiently confident matching image found.",
        "checked_images": checked_images
    }




if __name__ == "__main__":

    result = find_best_recipe_image(
        recipe_name="Matar Paneer",
        page_url=(
            "https://foodviva.com/"
            "punjabi-recipes/matar-paneer-recipe"
        )
    )

    print("\nAUTOMATIC RECIPE IMAGE SELECTION")
    print("-" * 50)

    print("Success:", result["success"])
    print("Selected image:", result.get("image_url"))
    print("Source:", result.get("source"))
    print("Confidence:", result.get("confidence"))
    print("Reason:", result["reason"])

    print("\nIMAGES CHECKED:")

    for item in result.get("checked_images", []):
        print("\nURL:", item["url"])
        print("Source:", item["source"])
        print("Validation:", item["validation"])
