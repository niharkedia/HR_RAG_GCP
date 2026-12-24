from langchain_google_genai import ChatGoogleGenerativeAI
from src import config


def llm_model():
    model=ChatGoogleGenerativeAI(
        model=config.LLM_MODEL_NAME,
        api_key=config.GOOGLE_API_KEY,
        temperature=0
    )
    return model
