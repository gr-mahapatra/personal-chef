
import json

from tools import search_recipes


result = search_recipes.invoke({
    "ingredients": "paneer, green peas and tomatoes"
})

data = json.loads(result)

print("\nPERSONAL CHEF RECIPE SEARCH")
print("=" * 60)

for recipe in data["recipes"]:

    print("\nRecipe:", recipe["title"])
    print("URL:", recipe["url"])
    print("Description:", recipe["description"][:200])

    print("Image URL:", recipe["image_url"])
    print("Image Source:", recipe["image_source"])
    print("Image Confidence:", recipe["image_confidence"])
    print("Image Reason:", recipe["image_reason"])

    print("-" * 60)
