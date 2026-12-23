import uuid
from functools import lru_cache

from langchain_qdrant import FastEmbedSparse,QdrantVectorStore, RetrievalMode
from qdrant_client import QdrantClient

from qdrant_client.models import FieldCondition,Filter,MatchAny,PayloadSchemaType


from src import config
from src.embeddings import get_embeddings

_ID_NAMESPACE=uuid.UUID("5b9c1a1e-8b1a-4f7d-9d5e-2b6a79d1e3f0")
_SPARSE_MODEL="Qdrant/bm25"

@lru_cache(maxsize=1)
def qdrantclient_creator()->QdrantClient:
    return QdrantClient(url=config.QDRANT_URL,api_key=config.QDRANT_API_KEY)

def collection_exists(collection_name:str)->bool:
    client =qdrantclient_creator()
    if not client.collection_exists(collection_name):
        return False
    return client.count(collection_name).count > 0


def load_vector_store(
    collection_name=config.QDRANT_COLLECTION_NAME,
    hybrid : bool = True
)->QdrantVectorStore:
    if not collection_exists(collection_name):
        raise RuntimeError(
            f"QdrantCollection '{collection_name}' is missing or empty. "
            f"Run 'python ingest.py' once to ingest the corpus."
        )

    kwargs = dict(
        collection_name=collection_name,
        embedding=get_embeddings(),
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY
    )
    if hybrid:
        kwargs["sparse_embedding"]=FastEmbedSparse(model_name=_SPARSE_MODEL)
        kwargs["retrieval_mode"]=RetrievalMode.HYBRID
    else:
        kwargs["retrieval_mode"]=RetrievalMode.DENSE

    return QdrantVectorStore.from_existing_collection(**kwargs)



def stable_chunk_id(chunk)->str:
    key=f"{chunk.metadata.get('source','')}::{chunk.page_content}"
    return str(uuid.uuid5(_ID_NAMESPACE,key))

def build_vector_store(chunks,hybrid:bool = True,collection_name:str=config.QDRANT_COLLECTION_NAME)->QdrantVectorStore:
    embedding_model=get_embeddings()

    kwargs=dict(
        documents=chunks,
        embedding=embedding_model,
        ids=[stable_chunk_id(c) for c in chunks],
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
        collection_name=collection_name
    )
    if hybrid:
            kwargs["sparse_embedding"]=FastEmbedSparse(model_name=_SPARSE_MODEL)
            kwargs["retrieval_mode"]=RetrievalMode.HYBRID
    else:
            kwargs["retrieval_mode"]=RetrievalMode.DENSE

    store=QdrantVectorStore.from_documents(**kwargs)

    store.client.create_payload_index(
        collection_name=collection_name,
        field_name="metadata.policy_category",
        field_schema=PayloadSchemaType.KEYWORD

    )

    return store

def get_retriever(
    vector_store:QdrantVectorStore,
    k:int=config.TOP_K_RESULTS,
    filter_categories:set[str] |list[str]|None =None
):
    search_kwargs={"k":k}

    if filter_categories:
        search_kwargs["filter"]=Filter(
            must=[FieldCondition(key="metadata.policy_category",match=MatchAny(any=list(
                filter_categories
            )))]

        )
    return vector_store.as_retriever(search_kwargs=search_kwargs)
