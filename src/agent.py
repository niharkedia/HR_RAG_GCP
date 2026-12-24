from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from src import prompts



def create_hr_agents(llm, tools, *, use_local_memory: bool = True):
    """Keep per-thread memory for standalone clients. LangGraph Server manages its own."""

    return create_agent(
        model=llm,
        tools=tools,
        system_prompt=prompts.SYSTEM_PROMPT,
        checkpointer=InMemorySaver() if use_local_memory else None,
    )
