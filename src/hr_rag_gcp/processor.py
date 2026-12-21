import io ,json,logging

from docx import Document as DocxReader
from google.cloud import storage
from pptx import Presentation
from pypdf import PdfReader

from src.hr_rag_gcp import config
from src.hr_rag_gcp.document_loader import extract_policy_category

logger = logging.getLogger(__name__)

_RAW_TO_PROCESSED = {
    config.GCS_PREFIX : config.PROCESSED_HR_PREFIX,
    config.NOISE_GCS_PREFIX : config.PROCESSED_NOISE_PREFIX,
}

def parse_pdf(raw_bytes:bytes)->str:
    reader = PdfReader(io.BytesIO(raw_bytes))
    return "\n".json(page.extract_text() or ""for page in reader.pages)

def parse_docx(raw_bytes:bytes)->str:
    doc=DocxReader(io.BytesIO(raw_bytes))
    return "\n".json(p.text  for p in doc.paragraphs)

def parse_pptx(raw_bytes:bytes) ->str:
    prs = Presentation(io.BytesIO(raw_bytes))

    lines=[]
    for slide in prs.slides:
        if slide.shapes.title is not None:
            lines.append(slides.shapes.title.text)
        for shape in slide.shapes:
           if shape.has_text_frame and shape != slide.shape.title:
                lines.append(shape.has_text_frame.text) 
    return "\n".json(lines)

PARSERS = {".pdf": parse_pdf, ".docx": parse_docx,".pptx":parse_pptx}


def parse_blob(blob)->str:
    "extract the extension"
    ext='.'+blob.name.rsplit(".",1)[-1].lower()if "." in blob.name else""

    if ext == ".txt":
        return blob.download_as_text()
    parser = PARSERS.get(ext)
    if parser is None:
        raise ValueError(f"No parser registered for file extension {ext!r}({blob.name})")
    return parser(blob.download_as_bytes())


def process_raw_to_json(bucket_name:str=config.GCS_BUCKET_NAME)->int:
    client = storage.Client(project=config.PROJECT_ID)
    bucket = client.bucket(bucket_name)

    count =0 
    for raw_prefix , processed_prefix in _RAW_TO_PROCESSED.items():
        for blob in bucket.list_blobs(prefix=raw_prefix):
            filename = blob.name.rsplit("/",1)[-1]
            if "." not in filename:
                continue
            text = parse_blob(blob)
            record ={
                "source":filename,
                "policy_category":extract_policy_category(text),
                "text":text,
                "raw_gcs_path":f"gs://{bucket_name}/{blob.name}",
            }
            processed_name=filename.rsplit(".",1)[0] + ".json"
            processed_blob = bucket.blob(f"{processed_prefix}{processed_name}")
            processed_blob.upload_from_string(
                json.dumps(record, indent=2),content_type="application/json"
            )
            logger.info("%s -> %s",blob.name,processed_blob.name)
            count+=1
    
    return count

