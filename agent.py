
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from tools import search_recipes
from vision import identify_ingredients
from audio import transcribe_audio

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

# Initialize the model
llm = ChatOpenAI(
    model="gpt-6-luna",
)

# Initialize conversation memory
memory = InMemorySaver()

# Create the Personal Chef agent
chef_agent = create_agent(
    model=llm,
    tools=[
        search_recipes,
        identify_ingredients,
    ],
    checkpointer=memory,
    system_prompt="""
    You are Personal Chef, a helpful cooking assistant.

    Your responsibilities:
    1. Help users prepare meals using available ingredients.
    2. Use identify_ingredients when the user provides a local
       kitchen image path.
    3. Separate clearly identified ingredients from uncertain ones.
    4. Ask the user to confirm uncertain ingredients before relying
       on them in recipes.
    5. Use search_recipes to find suitable recipes.
    6. Include recipe titles and source URLs.
    7. Respect the user's dietary and cooking preferences.
    8. Never invent search results or claim an ingredient was
       identified when it was uncertain.
    """
)


def display_response(response):
    """Display only the final user-facing text."""

    final_message = response["messages"][-1]
    content = final_message.content

    if isinstance(content, str):
        print(content)
    elif isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                print(block.get("text", ""))


if __name__ == "__main__":

    # A thread ID identifies one conversation
    config = {
        "configurable": {
            "thread_id": "personal-chef-demo"
        }
    }

    print("Personal Chef is ready!")
    print("Type 'exit' to end the conversation.\n")

    while True:
        user_input = input("You (or type /audio followed by file path): ")

# Check whether the user wants to send an audio file
        if user_input.startswith("/audio "):
            audio_path = user_input[len("/audio "):].strip()

            print("\nTranscribing audio...")

            user_input = transcribe_audio(audio_path)

            print("Transcribed message:", user_input)

        if user_input.lower().strip() == "exit":
            print("Personal Chef: Happy cooking!")
            break

        response = chef_agent.invoke(
            {
                "messages": [
                    {"role": "user", "content": user_input}
                ]
            },
            config=config,
        )

        print("\nPersonal Chef:")
        display_response(response)
        print("\n" + "-" * 50 + "\n")
