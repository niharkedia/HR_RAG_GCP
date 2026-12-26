FROM python:3.13.11-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/

COPY requirements.txt .
RUN uv pip install --system --no-cache -r requirements.txt

RUN useradd --create-home --uid 10001 appuser
USER appuser

RUN python -c "from fastembed import SparseTextEmbedding; SparseTextEmbedding(model_name='Qdrant/bm25')"

COPY src/*.py ./src/
COPY data/ ./data/
COPY evaluations/*.py ./evaluations/
COPY app.py ingest.py main.py security_test.py ./

ENV PORT=8080
EXPOSE 8080

CMD ["sh", "-c", "exec streamlit run app.py --server.port=\"${PORT}\" --server.address=0.0.0.0 --server.headless=true"]
