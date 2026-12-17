
from pathlib import Path
import base64

from dotenv import load_dotenv
from openai import OpenAI
from langchain.tools import tool

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

client = OpenAI()


@tool
def identify_ingredients(image_path: str) -> str:
    """Identify food ingredients visible in a kitchen or refrigerator image.
    Use this tool when the user provides a local image file path.
    """

    path = Path(image_path)

    if not path.exists():
        return f"Image not found: {image_path}"

    mime_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
    }

    mime_type = mime_types.get(path.suffix.lower())

    if mime_type is None:
        return "Unsupported image format. Use JPG, PNG or WEBP."

    encoded_image = base64.b64encode(
        path.read_bytes()
    ).decode("utf-8")

    response = client.chat.completions.create(
        model="gpt-6-luna",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": """
                        Identify the clearly visible food ingredients.
                        Separate confirmed ingredients from uncertain items.
                        Never guess an ingredient that cannot be identified.
                        """
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{encoded_image}",
                            "detail": "high",
                        },
                    },
                ],
            }
        ],
    )

    return response.choices[0].message.content
