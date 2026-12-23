from langchain_google_genai import ChatGoogleGenerativeAI
from src import config


def llm_model():
    model=ChatGoogleGenerativeAI(
        model=config.LLM_MODEL_NAME,
        vertexai=True,
        project=config.PROJECT_ID,
        location=config.LOCATION,
        temperature=0
    )
    return model
