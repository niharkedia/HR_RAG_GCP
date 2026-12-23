import logging
import os 

_CONFIGURED=False

def configure_logging(level : "str | int |None"=None)->None:
    global _CONFIGURED
    if _CONFIGURED:
        return
    logging.basicConfig(
        level=level or os.getenv("LOG_LEVEL","INFO"),
        format="%(message)s"
    )


    logging.getLogger("src").setLevel(level or os.getenv("LOG_LEVEL","INFO"))
    _CONFIGURED= True