
# 👨‍🍳 Personal Chef – AI Cooking Assistant

Your kitchen. Your ingredients. Your inspiration.

Personal Chef is a multimodal AI-powered cooking assistant built using LangChain, OpenAI and Streamlit. It helps users discover recipes from available kitchen ingredients, identify ingredients from kitchen photographs, and interact through voice.

## ✨ Features

- **AI Recipe Discovery:** Find recipes using leftover or available ingredients through Tavily web search.
- **Kitchen Image Recognition:** Upload a photograph of your fridge or pantry and identify visible ingredients using AI vision.
- **Voice Interaction:** Record cooking requests and convert speech into text.
- **Recipe Image Extraction:** Extract recipe images directly from recipe webpages using BeautifulSoup.
- **AI Image Validation:** Use a vision-capable model to check whether extracted photographs match the requested recipe.
- **Conversation Memory:** Maintain conversational context during an active session.
- **Personalized Recommendations:** Customize cuisine, spice level, cooking time and dietary preferences.
- **Interactive Interface:** A Streamlit interface with recipe cards, image uploads and voice recording.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| AI Framework | LangChain |
| Language Model | OpenAI |
| Agent Framework | LangGraph |
| Recipe Search | Tavily |
| Image Understanding | OpenAI Vision |
| Voice Transcription | OpenAI Audio API |
| Web Scraping | BeautifulSoup4, Requests |
| Frontend | Streamlit |
| Environment Management | Python virtual environment / uv |

## 🏗️ Project Architecture

```text
personal_chef/
│
├── app.py                  # Streamlit application
├── agent.py                # LangChain agent and memory
├── tools.py                # Recipe search tool
├── vision.py               # Kitchen image recognition
├── audio.py                # Voice transcription
├── recipe_images.py        # Recipe image extraction
├── requirements.txt        # Python dependencies
├── README.md
├── .gitignore
│
└── .streamlit/
    └── config.toml         # Streamlit theme configuration
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/gr-mahapatra/personal-chef.git
cd personal-chef
```

### 2. Create a virtual environment

Using Python:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

Create a `.env` file in the project root.

Add your API keys:

```env
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Never commit your `.env` file or expose API keys publicly.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔑 Required API Services

- OpenAI API – Language model, image understanding and audio transcription.
- Tavily API – Web search for recipe discovery.

API access and usage may incur charges depending on your provider's pricing.

## 🧠 Conversation Memory

The application uses in-memory conversation persistence.

Conversation context is maintained during the active application process. It is not intended as permanent storage and is lost when the process restarts.

## 🚀 Future Enhancements

- Improved recipe ranking and filtering.
- More efficient image validation and caching.
- Recipe nutrition information.
- Save favorite recipes.
- Enhanced mobile-friendly interface.
- Persistent user preferences.

## 👨‍💻 Author

Developed as a hands-on AI application project exploring LangChain agents, multimodal AI, web search and Streamlit.

---

**Personal Chef – Your kitchen. Your ingredients. Your inspiration.**
