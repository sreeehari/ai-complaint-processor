import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}


def _read_txt(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _read_pdf(file_path: str) -> str:
    import pdfplumber

    pages = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
    return "\n".join(pages)


def _read_docx(file_path: str) -> str:
    from docx import Document

    doc = Document(file_path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def ingest_document(file_path: str) -> Optional[str]:
    """Read a document and return its text content, or None on failure."""
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext not in SUPPORTED_EXTENSIONS:
        logger.warning(f"Unsupported format '{ext}': {path.name}")
        return None

    try:
        if ext == ".txt":
            return _read_txt(file_path)
        elif ext == ".pdf":
            return _read_pdf(file_path)
        elif ext == ".docx":
            return _read_docx(file_path)
    except Exception as e:
        logger.error(f"Failed to read '{path.name}': {e}")
        return None


def get_documents(data_dir: str) -> list[dict]:
    """Return a sorted list of {file_name, file_path} dicts from data_dir."""
    data_path = Path(data_dir)
    if not data_path.exists():
        logger.error(f"Data directory not found: {data_dir}")
        return []

    docs = []
    for file_path in sorted(data_path.iterdir()):
        if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            docs.append({"file_name": file_path.name, "file_path": str(file_path)})
            logger.info(f"Discovered: {file_path.name}")

    logger.info(f"Total documents found: {len(docs)}")
    return docs
