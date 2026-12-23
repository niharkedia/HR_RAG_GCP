from langchain_text_splitters import RecursiveCharacterTextSplitter

from src import config


def split_documents_into_chunks(documents):
    text_splitters = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,chunk_overlap=config.CHUNK_OVERLAP
    )
    return text_splitters.split_documents(documents)