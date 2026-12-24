"""01 config-every setting ,read from .env. everything imports this 
it holds values only (keys , urls , models ids,sizes). """

import os 
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID= os.getenv("PROJECT_ID")
LOCATION =  os.getenv("LOCATION")
REGION=  os.getenv("REGION")

GCS_BUCKET_NAME = os.getenv("GCS_BUCKET_NAME")

GCS_PREFIX="raw/hr-policies/"
NOISE_GCS_PREFIX="raw/other-data/"

PROCESSED_HR_PREFIX="processed/hr-policies/"
PROCESSED_NOISE_PREFIX="processed/other-data/"


QDRANT_API_KEY= os.getenv("QDRANT_API_KEY")
QDRANT_URL= os.getenv("QDRANT_URL")
QDRANT_COLLECTION_NAME= os.getenv("QDRANT_COLLECTION_NAME")


JINA_API_KEY = os.getenv("JINA_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

LANGSMITH_TRACING=os.getenv("LANGSMITH_TRACING")
LANGSMITH_ENDPOINT=os.getenv("LANGSMITH_ENDPOINT")
LANGSMITH_API_KEY=os.getenv("LANGSMITH_API_KEY")
LANGSMITH_PROJECT=os.getenv("LANGSMITH_PROJECT")
LANGSMITH_AGENT_ENVIRONMENT=os.getenv("LANGSMITH_AGENT_ENVIRONMENT")



LLM_MODEL_NAME = os.getenv("LLM_MODEL","gemini-3.5-flash-lite")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
EMBEDDING_MODEL_NAME=os.getenv("EMBEDDING_MODEL_NAME","jina-embeddings-v2-base-en")

RERANKER_MODEL_NAME=os.getenv("RERANKER_MODEL_NAME","jina-reranker-v2-base-multilingual")

CHUNK_SIZE=200
CHUNK_OVERLAP=60    

TOP_K_RESULTS=5

RERANK_CANDIDATE_K=12

def check_api_keys()->None:
    missing=[
        name for name , value in[
            ("PROJECT_ID",PROJECT_ID),
            ("GEMINI_API_KEY",GEMINI_API_KEY),
            ("JINA_API_KEY",JINA_API_KEY),
            ("QDRANT_URL",QDRANT_URL),
            ("QDRANT_API_KEY",QDRANT_API_KEY),
            ("GCS_BUCKET_NAME",GCS_BUCKET_NAME),
        ]
        if not value
    ]
    if missing:
        raise ValueError(f"Missing required .env values: {','.join(missing)}")

        