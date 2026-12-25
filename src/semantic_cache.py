## created my own semantic cached

## drawback that can be improved is i am right now applied a simple memory backing not very advanced level
import logging,time,numpy as np
from collections import deque
from langsmith import traceable
from src import config
from src.embeddings import get_embeddings

logger = logging.getLogger(__name__)

class SemanticCache:
    def __init__(
        self,
        threshold:float=config.SEMANTIC_CACHE_THRESHOLD,
        max_entries:int=config.SEMANTIC_CACHE_MAX_ENTRIES,
        ttl_seconds:int=config.SEMANTIC_CACHE_TTL_SECONDS
    ):  
        self.threshold = threshold
        self.entries :"deque[dict]"=deque(maxlen=max_entries)
        self.ttl_seconds = ttl_seconds
        self.embedding_model = get_embeddings()
        self.last_embedd : "tuple[str,np.ndarray] |None" =None 
        # Structure to store cache entries:
        # list of tuples: [(embedding, text, timestamp), ...]
        self._cache = deque(maxlen=max_entries)

    def embed(self,question:str)->np.ndarray:
        if self.last_embedd is not None and self.last_embedd[0] == question:
            return self.last_embedd[1]

        vec = np.asarray(self.embedding_model.embed_query(question),dtype=float)
        self.last_embedd=(question,vec)
        return vec
    
    def fresh_entries(self)->list[dict]:
        if self.ttl_seconds <=0:
            return list(self.entries)
        cutoff = time.monotonic() - self.ttl_seconds
        return [ e for e in self.entries if e["stored_at"] >= cutoff]

    @traceable(name="semantic cache lookup")
    def lookup(self,question:str)->str|None:
        entries = self.fresh_entries()
        if not entries:
            logger.info("CACHE MISS(cache empty)")
            return None
        
        raw = self.embed(question)
        query = raw / (np.linalg.norm(raw) or 1.0)

        matrix = np.vstack([e["embedding"] for e in entries])
        row_norms = np.linalg.norm(matrix,axis=1)
        row_norms[row_norms == 0] = 1.0
        scores = (matrix / row_norms[: , None]) @ query

        best_idx = int(np.argmax(scores))
        best_scores = float(scores[best_idx])

        if best_scores >= self.threshold:
            best = entries[best_idx]
            logger.info(
                "CACHE HIT (similarity = %.3f vs %r) - skipping retrieval +LLM",
                best_scores,
                best["question"],
            )
            return best["answer"]

        logger.info("CACHE MISS (best similarity = %.3f)",best_scores)
        return None

    
def store(self , question : str , answer :str)->None:

    self.entries.append(
        {
            "embedding":self.embed(question),
            "question":question,
            "answer":answer,
            "stored_at":time.monotonic()
        }
    )