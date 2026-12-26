import logging 
from langgraph.checkpoint.memory import InMemorySaver
from src import config,thread_memory
from src.agent import create_hr_agent,create_reliability_agent
from src.guardrails import check_input,check_output
from src.llm import llm_model
from src.tools import create_search_tool,create_guarded_search_tool
from src.vector_store import collection_exists,load_vector_store
from src.semantic_cache import SemanticCache


logger=logging.getLogger(__name__)

INPUT_BLOCKED_MESSAGE = " I can't process that request - it was flagged by the input safety guardrail"
OUTPUT_BLOCKED_MESSAGE = "I can't share that answer as generated - it was flagged by the output safety guardrail"

def boostrap_collection(collection_name:str,ingest_fn)->None:
    if collection_exists(collection_name):
        return

    logger.info("Collection '%s' not found -running first-time ingestion.",collection_name)
    from src.ingestion import upload_corpus_to_gcs

    upload_corpus_to_gcs()
    ingest_fn()
    

def resolve_checkpointer(checkpointer):

    if checkpointer is None:
        return InMemorySaver()
    if checkpointer is False:
        return None
    return checkpointer

def build_guardrail_assistant(collection_name:str,ingest_fn,checkpointer=None):

    config.check_api_keys()
    boostrap_collection(collection_name,ingest_fn)

    vector_store=load_vector_store(collection_name)
    agent = create_reliability_agent(
        llm_model(),
        [create_guarded_search_tool(vector_store)],
        checkpointer=resolve_checkpointer(checkpointer)
    )
    return agent,SemanticCache()


def build_hr_assistant(checkpointer=None):
    from src.ingestion import ingest_hr_polices

    return build_guardrail_assistant(config.QDRANT_COLLECTION_NAME,ingest_hr_polices,checkpointer)


def build_reliability_assistant(checkpointer=None):
    from src.ingestion import ingest_noisy_corpus

    return build_guardrail_assistant(config.QDRANT_NOISY_COLLECTION_NAME, ingest_noisy_corpus, checkpointer)


def build_plan_assistant(checkpointer=None):
    from src.ingestion import ingest_hr_polices

    config.check_api_keys()
    boostrap_collection(config.QDRANT_COLLECTION_NAME,ingest_hr_polices)

    vector_store=load_vector_store(config.QDRANT_COLLECTION_NAME)
    return create_hr_agent(
        llm_model(),
        [create_search_tool(vector_store)],
        checkpointer=resolve_checkpointer(checkpointer)
    )
### ASKING---------------------------------------------------
def ask_plain(agent,question:str,thread_id:str="default-session")->str:

    return thread_memory.invoke_agent(agent, question, thread_id).text


def ask(agent,cache,question:str,thread_id:str="default-session")->str:

    screen_text = thread_memory.input_text_for_screening(agent,question,thread_id)
    input_ok,input_reason = check_input(screen_text)
    logger.info("INPUT GUARDRAIL : %s(%s)", "pass" if input_ok else "block" ,input_reason)

    if not input_ok:
        return INPUT_BLOCKED_MESSAGE

    cached_answer = cache.lookup(question)
    if cached_answer  is not None:
        thread_memory.record_turn(agent,thread_id,question,cached_answer)
        return cached_answer
    
    message = thread_memory.invoke_agent(agent,question,thread_id)
    answer=message.text

    output_ok,output_reason=check_output(answer)
    logger.info("OUTPUT GUARDRAIL : %s(%s)", "pass" if output_ok else "block" ,output_reason)
    
    if not output_ok:
        thread_memory.overwrite_answer(agent,thread_id,message,OUTPUT_BLOCKED_MESSAGE)
        return OUTPUT_BLOCKED_MESSAGE
    
    cache.store(question,answer)
    return answer

ask_reliability=ask
