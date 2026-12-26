from pathlib import Path

from langchain.tools import tool
from src import config
from src.document_loader import extract_policy_category
from src.reranker import rerank,rerank_with_scores
from src.vector_store import get_retriever

NOT_FOUND_SENTINEL = "NOT_FOUND: no relevant HR policy content matched this question."


def matching_policy(chunk):
    """Expand a verified HR hit using the bundled policy, keeping split clauses together."""
    source = chunk.metadata.get("source")
    category = chunk.metadata.get("policy_category")
    if category not in config.HR_POLICY_CATEGORIES:
        return None
    for path in (Path(__file__).resolve().parents[1] / "data").glob("*.txt"):
        if path.name != source or path.is_symlink():
            continue
        text = path.read_text(encoding="utf-8-sig")
        excerpt = " ".join(chunk.page_content.split())
        if extract_policy_category(text) == category and excerpt and excerpt in " ".join(text.split()):
            return text
    return None


def create_search_tool(vector_store):

    "Return a @tool function that searches + reranks the hr policy co""rpus"
    @tool
    def search_hr_policy(question:str)->str:
        """
        Search the HR policy documents for information about leave , work from home , 
        probation , notice period , reimbursement,code of conduct,holidays,maternity/
        paternity leave , travel expense , or the exit process."""
        retriever=get_retriever(vector_store=vector_store,k=config.RERANK_CANDIDATE_K)
        candidates= retriever.invoke(question)
        top_chunks = rerank(question,candidates=candidates,top_n=config.TOP_K_RESULTS)

        return "\n\n".join(
            f"[Source:{c.metadata['source']}]\n{c.page_content}"  for c in top_chunks
        )
    
    return search_hr_policy

def create_guarded_search_tool(vector_store):
    """
    Guarded version of the search tool .Two-layer scope guardrail:

    1. Retrieval is hard-filtered to config.HR_POLICY_CATEGORIES — non-HR
       chunks (Finance/Sales/Operations/Business) can never be returned by
       this tool at all, regardless of embedding similarity.
    2. The reranked top result must clear config.RELEVANCE_THRESHOLD, or
       the tool reports NOT_FOUND instead of a weak, technically-in-scope
       match — this is what RELIABILITY_SYSTEM_PROMPT tells the agent to
       treat as "politely refuse," not "guess anyway."
    """

    @tool
    def search_hr_policy(question:str)->str:
        """
        Search the HR policy documents for information about leave , work from home,
        proabation,notice period , reimbursement,code of conduct , holidays ,maternity and parternity leave,
        travel expense or the exit process.Do not use this for finance,sales , operations or business questons-
        it will not find anything.
        """
        retriever=get_retriever(
            vector_store=vector_store,k=config.RERANK_CANDIDATE_K,filter_categories=config.HR_POLICY_CATEGORIES
        )
        candidates=retriever.invoke(question)
        if not candidates:
            return NOT_FOUND_SENTINEL

        ranked=rerank_with_scores(question,candidates,top_n=config.TOP_K_RESULTS)

        if not ranked or ranked[0][1] < config.RELEVANCE_THRESHOLD:
            return NOT_FOUND_SENTINEL 
    
        top = ranked[0][0]
        policy = matching_policy(top)
        if policy:
            source = top.metadata["source"]
            return f"[Source: {source}]\n{policy}"
        return "\n\n".join(
            f"[Source: {c.metadata['source']}]\n{c.page_content}"
            for c, score in ranked
        )

    return search_hr_policy


