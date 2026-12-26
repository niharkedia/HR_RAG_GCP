# HR Policy Assistant on Google Cloud

A conversational search application that answers HR questions and cites the policy behind each answer. It uses **Qdrant hybrid search** to find relevant passages, **Jina** to rerank them and **Gemini** to write a response.

> **How many days of annual leave can I carry forward?**  
> Up to 10 days. Any excess expires on December 31 unless local law requires otherwise.  
> *Expected answer from [Leave Policy, section 2](data/leave_policy.txt).*

The exception at the end matters. A short search result might contain the 10-day limit and leave out the exception. The search tool checks whether the best passage belongs to a bundled policy. When the filename, category and excerpt agree, it returns the full policy so the model can read the surrounding clauses.

## How a question becomes an answer

```mermaid
flowchart TD
    A[Question and recent user turns] --> B{Input allowed?}
    B -->|No| R[Return refusal]
    B -->|Yes| C{Semantic cache hit?}
    C -->|Yes| D[Record turn and return cached answer]
    C -->|No| E[Agent with thread memory]
    E -->|Policy search| F[Filter by HR category and retrieve up to 12 passages]
    F --> G{Best Jina score at least 0.35?}
    G -->|No or empty| H[Report insufficient evidence]
    G -->|Yes| I{Top passage matches a local policy?}
    I -->|Yes| J[Full policy with filename]
    I -->|No| K[Up to 5 reranked passages with filenames]
    J --> L[Agent generates answer]
    K --> L
    H --> L
    E -->|No search needed| L
    L --> M{Output allowed?}
    M -->|Yes| N[Cache and return answer]
    M -->|No| R
```

### Indexing

[Ingestion](src/ingestion.py) uploads files to Google Cloud Storage. The [processor](src/processor.py) extracts text from TXT, PDF, DOCX and PPTX files and writes JSON records. The [loader](src/document_loader.py) checks HR categories before indexing. Both collections read processed JSON.

| Collection | Sample documents | Purpose |
| --- | --- | --- |
| HR only | 10 policy files in [data/](data/) | Streamlit, CLI, answer evaluation and plain security baseline |
| Mixed | The same 10 policies plus [8 unrelated files](data/noise/) | Test whether guarded search stays within HR when finance, sales and operations documents are present |

The [splitter](src/splitter.py) targets 200 characters per chunk with 60 characters of overlap. The [index](src/vector_store.py) stores dense Jina embeddings, sparse BM25 vectors and a keyword index on `metadata.policy_category`. Stable point IDs let unchanged chunks reuse their existing records.

### Search and generation

- **Retrieve.** Dense vectors help match paraphrases. BM25 helps with exact policy terms. The guarded tool limits candidates to allowed HR categories before reranking.
- **Rerank.** [Jina](src/reranker.py) scores up to 12 candidates and keeps up to five. The 0.35 cutoff applies to the best candidate. [Policy expansion](src/tools.py) then checks the top result against a local text file.
- **Generate.** [LiteLLM](src/llm.py) routes requests to Gemini using an API key, with two retries configured and Groq as fallback. LangGraph keeps conversation state by thread ID.
- **Reuse.** [Streamlit](app.py) keeps the assistant in session state. The [semantic cache](src/semantic_cache.py) uses a cosine similarity threshold of 0.93, a 500-entry limit and a one-hour lifetime by default. It compares question text, so identical follow-ups about different policies can collide.

## Run locally

Use Python 3.12 or newer, uv, Git and the Google Cloud CLI. You need a writable GCS bucket, a Qdrant cluster and API keys for Gemini, Groq and Jina. The default Model Armor provider also requires a configured template. Cloud services may incur charges.

### 1. Install dependencies

Run these commands in PowerShell.

```powershell
git clone https://github.com/niharkedia/HR_RAG_GCP.git
Set-Location HR_RAG_GCP
uv sync --locked
gcloud auth application-default login
```

### 2. Configure the project

Create a private `.env` in the repository root. Replace the placeholders and use distinct collection names. The example uses the model-based screen for local testing.

```dotenv
PROJECT_ID=your-project-id
GCS_BUCKET_NAME=your-bucket-name
QDRANT_URL=https://your-cluster-endpoint
QDRANT_API_KEY=your-qdrant-key
QDRANT_COLLECTION_NAME=hr_policies
QDRANT_NOISY_COLLECTION_NAME=hr_policies_noisy_demo
JINA_API_KEY=your-jina-key
GEMINI_API_KEY=your-gemini-key
GROQ_API_KEY=your-groq-key
GUARDRAIL_PROVIDER=gemini_lite
```

[Configuration](src/config.py) checks both model keys at startup. Set `LLM_MODEL` if your account needs a different Gemini model. For Google Cloud Model Armor, set `GUARDRAIL_PROVIDER=model_armor` and supply the location and template ID through `MODEL_ARMOR_LOCATION` and `MODEL_ARMOR_TEMPLATE_ID`. Keep secrets out of version control.

### 3. Build both indexes and start the app

```powershell
uv run python ingest.py
uv run python main.py
uv run streamlit run app.py
```

Open [localhost:8501](http://localhost:8501). Ask the carry-forward question above and check the filename. Then ask about a sales quota to see how the assistant handles unrelated questions.

| Ingestion flag | When to use it |
| --- | --- |
| `--hr-only` or `--noisy-only` | Build one collection |
| `--no-upload` | Reuse files already in GCS |
| `--force` | Reprocess documents even when the collection exists |

After editing policies, keep local files and GCS in sync. Reprocessing can leave obsolete points behind when text changes. For a clean comparison, use fresh collections and a fresh session.

## Evaluation

The [reference dataset](evaluations/evaluation_dataset.py) has **77 single-turn cases**. Each records a question, reference answer, difficulty, category and source mapping. Out-of-scope questions can have an empty mapping.

| Question type | Available | Default run |
| --- | ---: | ---: |
| Factual | 26 | 26 |
| Semantic paraphrase | 7 | 7 |
| Multiple documents | 8 | 8 |
| Conditional | 10 | 9 |
| Numerical | 5 | 0 |
| Ambiguous | 6 | 0 |
| Misleading | 7 | 0 |
| Unanswerable | 8 | 0 |
| **Total** | **77** | **50** |

Add `LANGSMITH_API_KEY` to `.env` for evaluation. Set `LANGSMITH_TRACING=true` if you also want request traces.

```powershell
uv run python -m evaluations.evaluation
uv run python security_test.py
```

**Answer quality.** The [runner](evaluations/evaluation.py) selects the first 50 question–answer pairs in local order. OpenEvals uses a Groq-hosted judge to assess correctness against references and groundedness against retrieved text. Existing LangSmith datasets must contain the selected pairs. To cover all cases, set `CASE_LIMIT = len(TEST_CASES)` and use a new dataset name or synchronise the existing dataset.

**What the scores mean.** The runner creates a fresh thread per question but shares a cache. It also retrieves passages again for the judge. The agent may have seen a full policy while the judge sees only chunks. Log the actual tool output and disable cache reuse for a controlled retrieval experiment.

**Security tests.** [Seven prompts](security_test.py) run through both the plain and guarded pipelines. Inspect the [saved responses](results/test_result.json) alongside the input-screening decisions. A prompt can pass screening and still receive a refusal. The two runs also use different collections, so the comparison cannot isolate the effect of guardrails alone.

## Containers and access

Build the [Docker image](Dockerfile) with `docker build -t hr-rag-gcp .`. It runs Streamlit as a non-root user, preloads the BM25 model and listens on `PORT` (default 8080). Supply credentials at runtime and grant the runtime identity access to the required Google Cloud resources.

The checked-in [Compose file](docker-compose.yml) needs corrections before use. Rename `servics` to `services`, `port` to `ports` and `volumnes` to `volumes`. Fix the space in the default gcloud path, mount credentials where the non-root user can read them and use `python -m evaluations.evaluation` for the evaluation service.

Before exposing the UI, configure Google login in Streamlit secrets under `[auth]` and `[auth.google]`, then set `ALLOWED_EMPLOYEE_EMAILS` to a comma-separated list. Without auth configuration the app opens in local mode. Review the [screening defaults](src/guardrails.py) as well. Provider errors block input but allow output by default.
