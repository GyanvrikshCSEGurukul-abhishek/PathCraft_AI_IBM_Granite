import os
from dotenv import load_dotenv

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
    Includes a clean fallback simulator if .env keys are not yet pasted so the UI always works.
    """
    cfg = get_ibm_config()

    if not cfg["is_configured"]:
        return (
            "⚠️ **[Demo Mode — `.env` me IBM API Key & Project ID paste karein]**\n\n"
            "IBM Granite model abhi offline demo response dikha raha hai. Root folder ki `.env` file me apni "
            "`WATSONX_API_KEY`, `WATSONX_URL`, aur `WATSONX_PROJECT_ID` paste karte hi live IBM Granite responses shuru ho jayenge!\n\n"
            "---\n"
            "**Adaptive AI Mentor Suggestion:**\n"
            "- Apne weekly milestones ko step-by-step complete karein aur har module ke mini-project ko GitHub par push karein.\n"
            "- Agar koi topic mushkil lage toh *'Beginner Bridge'* mode on karke foundational concepts revise karein."
        )

    try:
        from langchain_ibm import ChatWatsonx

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
        return f"❌ **IBM watsonx.ai Connection Error:** `{str(e)}`\n\nKripya `.env` file me apni API Key, URL, aur Project ID verify karein."
