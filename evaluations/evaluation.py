import logging
from uuid import uuid4
from langchain_openai import ChatOpenAI
from openevals.llm import create_llm_as_judge
from openevals.prompts import CORRECTNESS_PROMPT,RAG_GROUNDEDNESS_PROMPT
from langsmith import Client
from src import config
from src.agent import create_reliability_agent
from evaluations.evaluation_dataset import DATASET_NAME,TEST_CASES
from src.llm import llm_model
from src.logger import configure_logging
from src.semantic_cache import SemanticCache
from src.pipeline import ask_plain,ask
from src.reranker import rerank
from src.tools import create_guarded_search_tool
from src.tracing import check_langsmith_tracing
from src.vector_store import get_retriever,load_vector_store


logger = logging.getLogger(__name__)
CASE_LIMIT = 50


def judge_llm()->ChatOpenAI:
    if not config.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is required for the evaluation judge.")
    return ChatOpenAI(
        model=config.JUDGE_MODEL_NAME,
        base_url=config.GROQ_BASE_URL,
        api_key=config.GROQ_API_KEY,
        temperature=0,
    )

def ensure_dataset(client:Client):
    if client.has_dataset(dataset_name=DATASET_NAME):
        logger.info("Dataset '%s' already exist -reusing it. ",DATASET_NAME)
        return client.read_dataset(dataset_name=DATASET_NAME)

    logger.info("Creating dataset '%s' with %d example(s). ",DATASET_NAME ,len(TEST_CASES[:CASE_LIMIT]))
    dataset = client.create_dataset(dataset_name=DATASET_NAME)
    client.create_examples(
        dataset_id=dataset.id,
        examples=[
            {"inputs": {"question":c["question"]} , "outputs":{"answer": c["answer"]}}
            for c in TEST_CASES[:CASE_LIMIT]
        ],
    )
    return dataset


def evaluator():

    check_langsmith_tracing()
    client = Client()
    dataset =ensure_dataset(client)

    # Select in local order even if the existing dataset has extra rows.
    pairs = [(c["question"], c["answer"]) for c in TEST_CASES[:CASE_LIMIT]]
    matches = {}
    for example in client.list_examples(dataset_id=dataset.id):
        pair = (example.inputs.get("question"), (example.outputs or {}).get("answer"))
        if pair in pairs:
            matches[pair] = example
    if len(matches) != CASE_LIMIT:
        raise ValueError(f"Only {len(matches)} of the first {CASE_LIMIT} test cases match in LangSmith.")

    vector_store=load_vector_store(config.QDRANT_COLLECTION_NAME)
    agent = create_reliability_agent(
        llm_model(),
        [create_guarded_search_tool(vector_store)]
    )
    cache = SemanticCache()
    retriever=get_retriever(
        vector_store,
        k=config.RERANK_CANDIDATE_K,
        filter_categories=config.HR_POLICY_CATEGORIES
    )

    def target(inputs:dict)->dict:
        question = inputs["question"]

        answer = ask(agent,cache,question,thread_id=f"eval-{uuid4()}")
        candidates=retriever.invoke(question)
        top_chunks = rerank(question,candidates,top_n=config.TOP_K_RESULTS)
        context = "\n\n".join(chunk.page_content for chunk in top_chunks)
        return {"answer":answer,"context":context}

    judge=judge_llm()

    correctness_evaluator = create_llm_as_judge(
        prompt=CORRECTNESS_PROMPT,feedback_key="correctness",judge=judge
    )
    groundedness_judge= create_llm_as_judge(
        prompt=RAG_GROUNDEDNESS_PROMPT,feedback_key="groundedness",judge=judge
    )

    def groundedness_evaluator(outputs:dict , **kwargs) ->dict:

        return groundedness_judge(outputs={"answer":outputs["answer"]}, context=outputs["context"])

    logger.info("Running evaluation against dataset '%s' - judge: %s",DATASET_NAME,config.JUDGE_MODEL_NAME)

    return client.evaluate(
        target,
        data=[matches[pair] for pair in pairs],
        evaluators=[correctness_evaluator,groundedness_evaluator],
        experiment_prefix ="hr-policy-eval",
        description = "HR policy assistant - correctness + groundedness (Groq gpt-oss-120b judge)",
    )


if __name__ == "__main__":
    configure_logging()
    evaluator()
