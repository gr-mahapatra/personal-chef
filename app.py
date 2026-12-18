import streamlit as st
import os
import uuid
import tempfile
from pathlib import Path

# Load Streamlit Cloud secrets into environment variables
if "OPENAI_API_KEY" in st.secrets:
    os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]

if "TAVILY_API_KEY" in st.secrets:
    os.environ["TAVILY_API_KEY"] = st.secrets["TAVILY_API_KEY"]

from agent import chef_agent
from audio import transcribe_audio

# -----------------------------------
# Voice recording state
# -----------------------------------

if "voice_widget_version" not in st.session_state:
    st.session_state.voice_widget_version = 0


def clear_voice_recording():
    st.session_state.voice_widget_version += 1

# -----------------------------------
# Page configuration
# -----------------------------------

st.set_page_config(
    page_title="Personal Chef",
    page_icon="👨‍🍳",
    layout="wide",
)


# -----------------------------------
# Personal Chef - Custom Styling
# -----------------------------------

st.markdown("""
<style>
/* Reduce top whitespace in main content */
.stMainBlockContainer {
    padding-top: 1.5rem !important;
}
/* Main application background */
.stApp {
    background-color: #F8F5ED;
    color: #294A36;
}

/* Main content area */
.main .block-container {
    max-width: 1250px;
    padding: 2rem 3rem 3rem 3rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #EAF0E6;
    border-right: 1px solid #D9E4D5;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #315B40;
}

/* Main headings */
h1, h2, h3 {
    color: #294A36 !important;
    font-weight: 700 !important;
}

/* Body text */
.stMarkdown p,
.stMarkdown li {
    color: #526B58;
}

/* Buttons */
.stButton > button {
    background-color: #477A58;
    color: #FFFFFF;
    border: none;
    border-radius: 12px;
    padding: 0.55rem 1rem;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background-color: #315B40;
    color: #FFFFFF;
    border: none;
}

/* Input fields */
.stTextInput input,
.stSelectbox div[data-baseweb="select"],
.stTextArea textarea {
    background-color: #FFFFFF;
    border-radius: 10px;
    border-color: #D9E4D5;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background-color: #FFFFFF;
    border: 1px solid #E4E9DF;
    border-radius: 16px;
    padding: 1rem;
    margin-bottom: 0.8rem;
}

/* Chat input */
[data-testid="stChatInput"] {
    background-color: #FFFFFF;
    border: 1px solid #D9E4D5;
    border-radius: 16px;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background-color: #F3F6EF;
    border: 1px dashed #91AD91;
    border-radius: 14px;
    padding: 0.5rem;
}

/* Audio input */
[data-testid="stAudioInput"] {
    background-color: #F3F6EF;
    border-radius: 14px;
    padding: 0.5rem;
}

/* Dividers */
hr {
    border-color: #DCE5D8 !important;
}

/* Success messages */
[data-testid="stAlert"] {
    border-radius: 12px;
}

/* Images */
[data-testid="stImage"] img {
    border-radius: 12px;
}

/* Responsive spacing */
@media (max-width: 768px) {
    .main .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}

</style>
""", unsafe_allow_html=True)


st.markdown("""
<style>

/* Header layout */
.chef-header {
    display: flex !important;
    align-items: center !important;
    gap: 16px;
    margin: 10px 0 28px 0;
}

/* Chef logo */
.chef-logo {
    width: 62px;
    height: 62px;
    min-width: 62px;
    background: #477A58;
    color: white;
    border-radius: 18px;
    display: flex !important;
    align-items: center;
    justify-content: center;
    font-size: 34px;
    box-shadow: 0 5px 14px rgba(49, 91, 64, 0.16);
}

/* Brand name */
.chef-title {
    color: #294A36 !important;
    font-size: 30px !important;
    font-weight: 800 !important;
    line-height: 1.2;
    letter-spacing: -0.8px;
}

/* Tagline */
.chef-subtitle {
    color: #718273 !important;
    font-size: 14px;
    margin-top: 5px;
}

/* Welcome banner */
.chef-welcome {
    background: linear-gradient(
        115deg,
        #E5EFE3 0%,
        #F1EBDD 100%
    );
    border: 1px solid #DCE6D8;
    border-radius: 22px;
    padding: 32px;
    margin-bottom: 28px;
    box-shadow: 0 5px 18px rgba(49, 91, 64, 0.05);
}

.welcome-eyebrow {
    color: #63836A !important;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.8px;
    margin-bottom: 12px;
}

.welcome-title {
    color: #294A36 !important;
    font-size: 30px !important;
    font-weight: 800 !important;
    line-height: 1.3;
    margin-bottom: 10px;
}

.welcome-description {
    color: #607462 !important;
    font-size: 15px;
    line-height: 1.7;
    max-width: 700px;
}

/* Consistent section heading style */
div[data-testid="stHeading"] h2 {
    font-size: 1.5rem !important;
    font-weight: 700 !important;
    margin-bottom: 0.6rem !important;
    color: #294A36 !important;
}

/* Custom Chat heading */
.section-heading {
    font-size: 1.5rem;
    font-weight: 700;
    color: #294A36;
    margin-bottom: 0.8rem;
}

/* Mobile adjustments */
@media (max-width: 768px) {
    .main .block-container {
        padding: 1.2rem 1rem;
    }

    .chef-welcome {
        padding: 22px;
    }

    .welcome-title {
        font-size: 24px !important;
    }

    .chef-title {
        font-size: 25px !important;
    }
}

</style>
""", unsafe_allow_html=True)


st.markdown("""
<div class="chef-header">
    <div class="chef-logo">👨‍🍳</div>
    <div>
        <div class="chef-title">Personal Chef</div>
        <div class="chef-subtitle">
            Your kitchen. Your ingredients. Your inspiration.
        </div>
    </div>
</div>

<div class="chef-welcome">
    <div class="welcome-eyebrow">YOUR PERSONAL COOKING ASSISTANT</div>
    <div class="welcome-title">
        Let's make something delicious!
    </div>
    <div class="welcome-description">
        Share what's in your kitchen. I'll help you discover
        recipes that match your taste and preferences.
    </div>
</div>
""", unsafe_allow_html=True)



# -----------------------------------
# Initialize conversation
# -----------------------------------

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []


# -----------------------------------
# Agent response helper
# -----------------------------------



def ask_chef(user_input):

    import json

    config = {
        "configurable": {
            "thread_id": st.session_state.thread_id
        }
    }

    # Read the selected preferences
    cuisine = st.session_state.get("cuisine", "Any")
    spice = st.session_state.get("spice_level", "Mild")
    cooking_time = st.session_state.get("cooking_time", 30)
    diet = st.session_state.get(
        "dietary_preference",
        "No restriction"
    )

    # Add preferences to the user request
    enhanced_input = f"""
    User request:
    {user_input}

    Current recipe preferences:
    - Cuisine: {cuisine}
    - Spice level: {spice}
    - Maximum cooking time: {cooking_time} minutes
    - Dietary preference: {diet}

    Please respect these preferences when recommending recipes.

    Do not recommend recipes that violate the dietary preference.
    If a recipe's preparation time is unknown, clearly label your
    cooking-time estimate rather than presenting it as verified.
    """

    response = chef_agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": enhanced_input,
                }
            ]
        },
        config=config,
    )

    # -----------------------------------------
    # Extract the chef's final response
    # -----------------------------------------

    content = response["messages"][-1].content

    if isinstance(content, str):
        answer = content

    elif isinstance(content, list):
        answer = "\n".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
        )

    else:
        answer = str(content)

    # -----------------------------------------
    # Extract structured recipe tool results
    # -----------------------------------------

    recipes = None

    for message in response["messages"]:

        if getattr(message, "name", None) == "search_recipes":

            tool_content = message.content

            if isinstance(tool_content, str):
                try:
                    tool_data = json.loads(tool_content)
                    recipes = tool_data.get("recipes", [])

                except json.JSONDecodeError:
                    recipes = None

    return {
        "answer": answer,
        "recipes": recipes
    }


# -----------------------------------
# Sidebar: Image upload
# -----------------------------------

with st.sidebar:

    # -----------------------------------
    # Recipe Preferences
    # -----------------------------------

    st.header("🍽️ Recipe Preferences")

    cuisine = st.selectbox(
        "Preferred Cuisine",
        [
            "Any",
            "Indian",
            "Chinese",
            "Italian",
            "Continental",
        ],
        key="cuisine",
    )

    spice_level = st.selectbox(
        "Spice Level",
        [
            "Mild",
            "Medium",
            "Hot",
        ],
        key="spice_level",
    )

    cooking_time = st.selectbox(
        "Maximum Cooking Time",
        [15, 30, 45, 60],
        format_func=lambda x: f"{x} minutes",
        key="cooking_time",
    )

    dietary_preference = st.selectbox(
        "Dietary Preference",
        [
            "No restriction",
            "Vegetarian",
            "Vegan",
            "Eggetarian",
            "Non-vegetarian",
        ],
        key="dietary_preference",
    )

    # -----------------------------------
    # Conversation Controls
    # -----------------------------------

    st.divider()
    st.header("💬 Conversation")

    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.messages = []

        clear_voice_recording()
        st.rerun()


    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.messages = []

        clear_voice_recording()
        st.rerun()

    st.divider()
    
st.header("📷 Kitchen Photo")

uploaded_image = st.file_uploader(
    "Upload your fridge or pantry photo",
    type=["jpg", "jpeg", "png", "webp"],
)

if uploaded_image:

    st.image(
        uploaded_image,
        caption="Your uploaded kitchen photo",
        use_container_width=True,
    )

    if st.button("Identify Ingredients", use_container_width=True):

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=Path(uploaded_image.name).suffix,
            ) as temp_file:

                temp_file.write(uploaded_image.getvalue())
                temp_path = temp_file.name

            prompt = f"""
            Please identify the ingredients in this kitchen image.
            Separate clearly identified ingredients from uncertain items.
            Ask me to confirm uncertain ingredients before recommending recipes.

            Image file path: {temp_path}
            """

            st.session_state.messages.append(
                {
                    "role": "user",
                    "content": "📷 Please identify the ingredients in my uploaded kitchen photo.",
                }
            )

            with st.spinner("Examining your kitchen photo..."):
                result = ask_chef(prompt)

            answer = result["answer"]
            recipes = result["recipes"] or []

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "recipes": recipes,
                }
            )

            st.success("Ingredient identification completed!")

        except Exception as e:
            st.error(f"Image processing failed: {e}")

        finally:
            if temp_path and Path(temp_path).exists():
                Path(temp_path).unlink()

        st.rerun()

    
    
# -----------------------------------
# Voice Input
# -----------------------------------

st.divider()

st.header("🎙️ Voice Input")

recorded_audio = st.audio_input(
    "Record your cooking request",
    key=f"voice_input_{st.session_state.voice_widget_version}",
)

if recorded_audio:

    # Show recording with a circular delete button
    col_audio, col_delete = st.columns([8, 1])

    with col_audio:
        st.audio(recorded_audio)

    with col_delete:
        if st.button(
            "×",
            key=f"delete_voice_{st.session_state.voice_widget_version}",
            help="Delete this recording",
        ):
            clear_voice_recording()
            st.rerun()

    if st.button(
        "🎙️ Send Voice Message",
        use_container_width=True,
        key=f"send_voice_{st.session_state.voice_widget_version}",
    ):

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".wav",
            ) as temp_file:

                temp_file.write(recorded_audio.getvalue())
                temp_path = temp_file.name

            with st.spinner("Transcribing your voice..."):
                transcribed_text = transcribe_audio(temp_path)

            if not transcribed_text.strip():
                st.warning("No speech was detected.")

            else:
                st.session_state.messages.append(
                    {
                        "role": "user",
                        "content": f"🎙️ {transcribed_text}",
                    }
                )

                with st.spinner(
                    "Personal Chef is preparing your response..."
                ):
                    result = ask_chef(transcribed_text)

                answer = result["answer"]
                recipes = result["recipes"] or []

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "recipes": recipes,
                    }
                )

                st.success("Voice message processed!")

                # Clear recording after successful processing
                clear_voice_recording()

                st.rerun()

        except Exception as e:
            st.error(f"Audio processing failed: {e}")

        finally:
            if temp_path and Path(temp_path).exists():
                Path(temp_path).unlink()


        


# -----------------------------------
# Display conversation
# -----------------------------------
st.markdown(
    '<div class="section-heading">💬 Chat with Personal Chef</div>',
    unsafe_allow_html=True
)

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        # Display the chat message
        st.markdown(message["content"])

        # Display recipe cards, if available
        recipes = message.get("recipes", [])

        if recipes:

            st.markdown("### 🍽️ Recipe suggestions")

            for recipe in recipes:

                with st.container(border=True):

                    col1, col2 = st.columns([1, 2])

                    with col1:

                        if recipe.get("image_url"):
                            st.image(
                                recipe["image_url"],
                                use_container_width=True
                            )
                        else:
                            st.caption("📷 Image unavailable")

                    with col2:

                        st.markdown(
                            f"**{recipe.get('title', 'Recipe')}**"
                        )

                        st.write(
                            recipe.get("description", "")
                        )

                        if recipe.get("image_url"):
                            st.caption("✓ Image visually validated")

                        if recipe.get("url"):
                            st.link_button(
                                "View Original Recipe ↗",
                                recipe["url"]
                            )



# -----------------------------------
# Chat input
# -----------------------------------

user_input = st.chat_input(
    "What ingredients do you have?"
)


# -----------------------------------
# Process text message
# -----------------------------------


if user_input:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input,
        }
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        with st.spinner("Personal Chef is thinking..."):
            result = ask_chef(user_input)

        answer = result["answer"]
        recipes = result["recipes"] or []

        st.markdown(answer)

        # Display recipe cards immediately
        if recipes:

            st.markdown("### 🍽️ Recipe suggestions")

            for recipe in recipes:

                with st.container(border=True):

                    col1, col2 = st.columns([1, 2])

                    with col1:

                        if recipe.get("image_url"):
                            st.image(
                                recipe["image_url"],
                                use_container_width=True
                            )
                        else:
                            st.caption("📷 Image unavailable")

                    with col2:

                        st.markdown(
                            f"**{recipe.get('title', 'Recipe')}**"
                        )

                        st.write(
                            recipe.get("description", "")
                        )

                        if recipe.get("image_url"):
                            st.caption("✓ Image visually validated")

                        if recipe.get("url"):
                            st.link_button(
                                "View Original Recipe ↗",
                                recipe["url"]
                            )

    # Save assistant response and recipes in chat history
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "recipes": recipes,
        }
    )

