from langchain.agents import create_agent
from src import prompts



def build_agent(llm,tools,system_prompt:str,checkpointer=None):
    kwargs ={}
    if checkpointer is not None:
        kwargs["checkpointer"]=checkpointer

    return create_agent(
        model=llm,
        tools=tools,
        system_prompt=system_prompt,
        **kwargs
    )


def create_hr_agent(llm, tools, checkpointer=None):
    return build_agent(
        llm=llm,
        tools=tools,
        system_prompt=prompts.SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )


def create_reliability_agent(llm,tools,checkpointer=None):
    return build_agent(llm,tools,prompts.RELIABILITY_SYSTEM_PROMPT,checkpointer=checkpointer)
