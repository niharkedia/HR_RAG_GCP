from langchain_community.embeddings import JinaEmbeddings
from src import config


def get_embeddings():
    embedd= JinaEmbeddings(
        jina_api_key=config.JINA_API_KEY,
        model_name=config.EMBEDDING_MODEL_NAME
    )
    return embedd