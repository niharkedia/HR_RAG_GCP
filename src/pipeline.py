import logging 

from src import config
from src.agent import create_hr_agents
from src.llm import llm_model
from src.tools import create_search_tool
from src.vector_store import collection_exists,load_vector_store


logger=logging.getLogger(__name__)


def boostrap_collection(collection_name:str,ingest_fn)->None:
    if collection_exists(collection_name):
        return

    logger.info("Collection '%s' not found -running first-time ingestion.",collection_name)
    from src.ingestion import upload_corpus_to_gcs

    upload_corpus_to_gcs()
    ingest_fn()
    
def build_hr_assistant(*, use_local_memory: bool = True):
    from src.ingestion import ingest_hr_polices

    config.check_api_keys()
    boostrap_collection(config.QDRANT_COLLECTION_NAME,ingest_hr_polices)

    vector_store = load_vector_store(config.QDRANT_COLLECTION_NAME)
    return create_hr_agents(
        llm_model(), [create_search_tool(vector_store)], use_local_memory=use_local_memory
    )


def ask(agent,question:str,thread_id:str="default-session")->str:

    response=agent.invoke(
        {"messages":[{"role":"user","content":question}]},
        config={"configurable": {"thread_id":thread_id}},

    )
    return response["messages"][-1].text
