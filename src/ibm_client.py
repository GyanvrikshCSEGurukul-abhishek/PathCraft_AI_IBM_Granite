import os
from dotenv import load_dotenv

try:
    from langchain_ibm import ChatWatsonx
    _LANGCHAIN_IBM_AVAILABLE = True
except ImportError:
    _LANGCHAIN_IBM_AVAILABLE = False

# Automatically load credentials from the root .env file
load_dotenv(override=True)


def get_ibm_config():
    """Reads IBM watsonx.ai credentials from .env without touching any code."""
    api_key = os.getenv("WATSONX_API_KEY", "").strip()
    url = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com").strip()
    project_id = os.getenv("WATSONX_PROJECT_ID", "").strip()
    model_id = os.getenv("WATSONX_MODEL_ID", "ibm/granite-3-8b-instruct").strip()

    is_configured = (
        bool(api_key)
        and api_key != "PASTE_YOUR_IBM_CLOUD_API_KEY_HERE"
        and bool(project_id)
        and project_id != "PASTE_YOUR_WATSONX_PROJECT_ID_HERE"
    )
    return {
        "api_key": api_key,
        "url": url,
        "project_id": project_id,
        "model_id": model_id,
        "is_configured": is_configured,
    }


def generate_granite_response(system_prompt: str, user_prompt: str, max_tokens: int = 900, temperature: float = 0.2) -> str:
    """
    Connects to IBM watsonx.ai Granite Chat Model using credentials from .env.
    Includes a clean fallback if .env keys are not yet configured so the UI always works.
    """
    cfg = get_ibm_config()

    if not cfg["is_configured"]:
        return (
            "⚠️ **[Demo Mode — IBM API Key & Project ID not configured]**\n\n"
            "IBM Granite is currently running in offline demo mode. Open the `.env` file in the root folder "
            "and paste your `WATSONX_API_KEY`, `WATSONX_URL`, and `WATSONX_PROJECT_ID` to enable live IBM Granite responses.\n\n"
            "---\n"
            "**Adaptive AI Mentor Suggestion:**\n"
            "- Complete your weekly milestones step by step and push each module's mini-project to GitHub.\n"
            "- If any topic feels difficult, revisit the foundational concepts before moving on."
        )

    if not _LANGCHAIN_IBM_AVAILABLE:
        return (
            "❌ **Missing dependency:** `langchain-ibm` is not installed.\n\n"
            "Run `pip install langchain-ibm ibm-watsonx-ai` and restart the app."
        )

    try:
        chat_model = ChatWatsonx(
            model_id=cfg["model_id"],
            url=cfg["url"],
            apikey=cfg["api_key"],
            project_id=cfg["project_id"],
            params={
                "decoding_method": "greedy" if temperature <= 0.1 else "sample",
                "max_new_tokens": max_tokens,
                "min_new_tokens": 20,
                "temperature": temperature,
                "repetition_penalty": 1.05,
            },
        )

        messages = [
            ("system", system_prompt),
            ("human", user_prompt),
        ]
        response = chat_model.invoke(messages)
        return response.content

    except Exception as e:
        return (
            f"❌ **IBM watsonx.ai Connection Error:** `{str(e)}`\n\n"
            "Please verify your `WATSONX_API_KEY`, `WATSONX_URL`, and `WATSONX_PROJECT_ID` in the `.env` file."
        )
