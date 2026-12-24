from src.logger import configure_logging
from src.pipeline import build_hr_assistant

configure_logging()

graph = build_hr_assistant(use_local_memory=False)
