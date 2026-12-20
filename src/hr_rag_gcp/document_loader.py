import json

from google.cloud import storage
from langchain_core.documents import Document

from src.hr_rag_gcp import config

## extract policies
def extract_policy_category(text:str) ->str:
    for line in text.splitlines()[:5]:
        stripped = line.strip().lower()
        if stripped.startswith("policy category"):
            return line.split(":",1)[1].strip()
        if stripped.startswith("category"):
            return line.split(":,1")[1].strip()
        return "Unknown"


## lod data from gcs
def load_documents_from_gcs(
    bucket_name :str=config.GCS_BUCKET_NAME,
    prefix:str = config.GCS_PREFIX,
    )->list[Document]:
    client = storage.Client(project=config.PROJECT_ID)
    bucket=client.bucket(bucket_name)

    documents=[]
    for blob in bucket.list_blobs(prefix=prefix):
        if not blob.name.endswith(".json"):
            continue
        record = json.loads(blob.download_as_text())
        documents.append(Document(
            page_content=record["text"],
            metadata={
                "source":record["source"],
                "policy_category":record["policy_category"],
                "gcs_path":record["gcs_path"]
            },
        ))
    return documents

    

def load_processed_documents_from_gcs(
    bucket_name :str=config.GCS_BUCKET_NAME,
    prefixes:tuple[str,...] = {config.PROCESSED_HR_PREFIX,config.PROCESSED_NOISE_PREFIX}
    )->list[Document]:
    client = storage.Client(project=config.PROJECT_ID)
    bucket=client.bucket(bucket_name)

    documents=[]
    for prefix in prefixes:
        for blob in bucket.list_blobs(prefix=prefix):
            if not blob.name.endswith(".json"):
                continue
            record = json.loads(blob.download_as_text())
            documents.append(Document(
                page_content=record["text"],
                metadata={
                    "source":record["source"],
                    "policy_category":record["policy_category"],
                    "gcs_path":record["gcs_path"]
                },
            ))
        return documents
