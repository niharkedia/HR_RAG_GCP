from langchain_google_genai import ChatGoogleGenerativeAI
from src import config


import litellm
from langchain_litellm import ChatLiteLLMRouter
from litellm import Router

litellm.drop_params=True

PRIMARY_GROUP ="hr-llm"
FALLBACK_GROUP="hr-llm-fallback"


router_:"Router | None" = None

## ADDED THE GATEWAY


def get_router()->Router:
    global router_
    if router_ is None:
        router_=Router(
            model_list=[
                { 
                    "model_name":PRIMARY_GROUP,
                    "litellm_params":{
                        "model": f"gemini/{config.LLM_MODEL_NAME}",
                        "api_key": config.GEMINI_API_KEY,   
                    },
                },
                {
                    "model_name":FALLBACK_GROUP,
                    "litellm_params":{
                        "model":f"groq/{config.FALLBACK_MODEL_NAME}",
                        "api_key":config.GROQ_API_KEY,
                    }
                }
            ],
            num_retries=2,
            fallbacks=[{PRIMARY_GROUP:[FALLBACK_GROUP]}],
        )
    return router_


def llm_model():
    model=ChatLiteLLMRouter(
        router=get_router(),
        model_name=PRIMARY_GROUP,
        temperature=0
    )
    return model
