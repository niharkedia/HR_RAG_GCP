from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent
from src import prompts



def create_hr_agents(llm,tools):
    """
    the agent . the checkpointer(InMemorySaver) is what gives the chat
    UIs real conversation memoery - without it, a follow-up like "
    i meant in detail" has zero context of the prior question and the agent 
    re-retrieves from scratch. Same thread_id across calls = remembers: a 
    new thread_id = clean stale (see pipeline.ask()).
    """

    return create_agent(
        model=llm,
        tools=tools,
        system_prompt=prompts.SYSTEM_PROMPT,
        checkpointer=InMemorySaver(),
    )