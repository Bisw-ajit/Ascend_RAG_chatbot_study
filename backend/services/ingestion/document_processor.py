"""
Process user-uploaded files (PDF, TXT) for RAG context.
Extracts text, chunks it, and returns chunks in the format expected by VectorStore.add_chunks.
"""

import io
import re
from pathlib import Path
from typing import List, Dict, Optional, Any

import logging

logger = logging.getLogger(__name__)

# Chunk size ~500 tokens (~2000 chars), overlap 50 tokens (~200 chars) per architecture
CHUNK_CHARS = 2000
CHUNK_OVERLAP = 200


def extract_text_from_pdf(file_path: Optional[str] = None, file_content: Optional[bytes] = None) -> List[Dict[str, Any]]:
    """
    Extract text from PDF by page. Returns list of {page_num, text}.
    Provide either file_path or file_content (bytes). Uses PyPDF2.
    """
    try:
        from PyPDF2 import PdfReader
    except ImportError:
        raise ImportError("PyPDF2 is required for PDF extraction. pip install PyPDF2")
    if file_content is not None:
        reader = PdfReader(io.BytesIO(file_content))
    elif file_path:
        reader = PdfReader(file_path)
    else:
        return []
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        text = _clean_text(text)
        if text.strip():
            pages.append({"page_num": i + 1, "text": text})
    return pages


def extract_text_from_txt(content: bytes, filename: str = "upload.txt") -> List[Dict[str, Any]]:
    """Treat entire content as one page."""
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        text = content.decode("latin-1")
    text = _clean_text(text)
    if not text.strip():
        return []
    return [{"page_num": 1, "text": text}]


def _clean_text(text: str) -> str:
    """Normalize whitespace and remove control characters."""
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    return text.strip()


def chunk_text(
    pages: List[Dict[str, Any]],
    chunk_size: int = CHUNK_CHARS,
    overlap: int = CHUNK_OVERLAP,
) -> List[Dict[str, Any]]:
    """
    Split page texts into overlapping chunks. Each chunk has: text, page_num, chunk_index.
    """
    chunks = []
    chunk_index = 0
    for page in pages:
        text = page["text"]
        page_num = page["page_num"]
        start = 0
        while start < len(text):
            end = start + chunk_size
            piece = text[start:end]
            if not piece.strip():
                start = end - overlap
                continue
            chunks.append({
                "text": piece.strip(),
                "page_num": page_num,
                "chunk_index": chunk_index,
            })
            chunk_index += 1
            start = end - overlap
    return chunks


def process_uploaded_file(
    file_path: Optional[str] = None,
    file_content: Optional[bytes] = None,
    filename: str = "upload",
    grade: int = 6,
    subject: str = "general",
    language: str = "english",
    session_id: Optional[str] = None,
    material_type: str = "class_notes",
) -> List[Dict[str, Any]]:
    """
    Process an uploaded file (PDF or TXT): extract text, chunk, and return chunks
    with metadata ready for embedding and vector store. No embeddings here.
    """
    if file_path and Path(file_path).exists():
        path = Path(file_path)
        suffix = path.suffix.lower()
    else:
        suffix = Path(filename).suffix.lower() if filename else ""

    if suffix == ".pdf":
        if file_path:
            pages = extract_text_from_pdf(file_path=file_path)
        elif file_content:
            pages = extract_text_from_pdf(file_content=file_content)
        else:
            return []
    elif suffix == ".txt" or not suffix:
        if file_content is None and file_path:
            file_content = Path(file_path).read_bytes()
        if file_content is None:
            return []
        pages = extract_text_from_txt(file_content or b"", filename)
    else:
        raise ValueError(f"Unsupported file type: {suffix}. Use .pdf or .txt")

    if not pages:
        return []

    raw_chunks = chunk_text(pages)
    # Build chunk_id prefix from filename + session for uniqueness
    safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", Path(filename).stem)[:50]
    prefix = f"upload_{session_id or 'default'}_{safe_name}"
    # Ensure unique chunk_ids (Chroma requires unique ids)
    seen = set()
    out = []
    for c in raw_chunks:
        base_id = f"{prefix}_{c['chunk_index']}"
        chunk_id = base_id
        i = 0
        while chunk_id in seen:
            chunk_id = f"{base_id}_{i}"
            i += 1
        seen.add(chunk_id)
        out.append({
            "chunk_id": chunk_id,
            "text": c["text"],
            "grade": grade,
            "subject": subject,
            "language": language,
            "chapter": "Uploaded",
            "page_num": c["page_num"],
            "section": filename,
            "chunk_index": c["chunk_index"],
            "token_count": len(c["text"].split()),
            "source_type": "uploaded",
            "source_file": filename[:256],
            "metadata": {
                "material_type": material_type,
                "session_id": session_id or "",
            },
        })
    return out
