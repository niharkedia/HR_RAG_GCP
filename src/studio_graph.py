from src.logger import configure_logging
from src.pipeline import build_hr_assistant

configure_logging()

graph, _ = build_hr_assistant(checkpointer=False)
