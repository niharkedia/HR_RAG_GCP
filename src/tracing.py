
import logging
from src import config

logger = logging.getLogger(__name__)

def check_langsmith_tracing()->None:

    tracing_on = (config.LANGSMITH_TRACING or "").lower() == "true"

    if tracing_on and config.LANGSMITH_API_KEY:
        logger.info(
            "Langsmith tracing ENABLED - project '%s' , tracces at '%s'",
            config.LANGSMITH_PROJECT,
            "https://smith.langchain.com"
        )
    else:
        logger.info("Langsmith tracing is OFF (set LANGSMITH_TRACING=true in .env to enable)")


    