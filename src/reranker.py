import requests
from src import config



JINA_RERANK_URL="https://api.jina.ai/v1/rerank"


def rerank(query: str, candidates: list, top_n: int = config.TOP_K_RESULTS) -> list:
    return [doc for doc, _ in rerank_with_scores(query, candidates, top_n)]


def rerank_with_scores(query: str, candidates: list, top_n: int = config.TOP_K_RESULTS) -> list:
    
    if not candidates:
        return []
    
    response=requests.post(
        JINA_RERANK_URL,
        headers={
            "Content-type":"application/json",
            "Authorization":f"Bearer {config.JINA_API_KEY}"
        },
        json={
            "model":config.RERANKER_MODEL_NAME,
            "query":query,
            "top_n":top_n,
            "documents":[c.page_content for c in candidates],
            "return_documents":False
        },
        timeout=30,   
    )

    response.raise_for_status()

    ranked=response.json()["results"]
    return [(candidates[r["index"]], r["relevance_score"]) for r in ranked]
