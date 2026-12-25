import logging
from langchain_core.messages import AIMessage,HumanMessage
from src import config

logger=logging.getLogger(__name__)

def thread_Config(thread_id:str)->dict:
    return {"configurable":{"thread_id":thread_id}}

def invoke_agent(agent,question:str,thread_id:str):

    response=agent.invoke(
        {"messages":[{"role":"user","content":question}]},
        config=thread_Config(thread_id)

    )
    return response["messages"][-1]

def record_turn(agent,thread_id:str,question:str,answer:str)->None:
    try:
        agent.update_state(
            thread_Config(thread_id),
            {"messages":[HumanMessage(content=question),AIMessage(content=answer)]}

        )
    except Exception :
        logger.debug("Could not write cache-hit turn to turn memory",exc_info=True)


def overwrite_answer(agent,thread_id:str,ai_message,replacement:str)->None:
    if not getattr(ai_message,"id",None):
        return

    try:
        agent.update_state(
            thread_Config(thread_id),
            {"messages":[AIMessage(id=ai_message.id,content=replacement)]},
        )
    except Exception:
        logger.debug("Could not overwrite blocked answer in thread memory ",exc_info=True)



def input_text_for_screening(agent,question:str,thread_id:str)->str:
    turns = config.GUARDRAIL_HISTORY_TURNS

    if turns <=0 :
        return 
    
    try:
        state=agent.get_state(thread_Config(thread_id))
        messages=(getattr(state,"values",None) or {}).get("messages",[])

    except Exception:
        logger.debug("Could not read conversation history for screening ",exc_info=True)
        return question

    prior =[]
    for m in [msg for msg in messages if getattr(msg ,"type","") == "human"][-turns:]:
        content = getattr(m,"content","")
        if isinstance(content,list):
            content =" ".join(
                part.get("text","") if isinstance(part,dict) else str(part)
                for part in content
            )
        
        content= str(content).strip()
        if content:
            prior.append(content)

        if not prior:
            return question
        
        return "\n".join([*prior,question])